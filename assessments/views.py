"""
Views for quizzes and assessments.
"""
import json
import random
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse, Http404
from django.utils import timezone
from django.utils.text import slugify
from django.db.models import Avg, Count

from .models import Quiz, Question, Answer, QuizAttempt, QuestionResponse, QuestionBank


def get_quiz_by_slug(slug):
    """Get a quiz by its slugified title."""
    for quiz in Quiz.objects.filter(is_active=True):
        if slugify(quiz.title) == slug:
            return quiz
    raise Http404("Quiz not found")


@login_required
def quiz_list(request):
    """List all available quizzes."""
    quizzes = Quiz.objects.filter(is_active=True).annotate(
        avg_score=Avg('attempts__percentage')
    )
    
    # Get user's latest attempts (SQLite compatible)
    latest_attempts = {}
    for attempt in QuizAttempt.objects.filter(user=request.user).order_by('-started_at'):
        if attempt.quiz_id not in latest_attempts:
            latest_attempts[attempt.quiz_id] = attempt
    
    context = {
        'quizzes': quizzes,
        'user_attempts': latest_attempts
    }
    
    return render(request, 'assessments/quiz_list.html', context)


@login_required
def quiz_detail(request, slug):
    """View quiz details before starting."""
    quiz = get_quiz_by_slug(slug)
    
    # Get user's previous attempts
    attempts = QuizAttempt.objects.filter(
        user=request.user,
        quiz=quiz
    ).order_by('-started_at')[:5]
    
    # Check if user can attempt
    completed_attempts = attempts.filter(status='completed').count()
    can_attempt = completed_attempts < quiz.max_attempts
    
    # Get best score
    best_attempt = attempts.filter(status='completed').order_by('-percentage').first()
    
    context = {
        'quiz': quiz,
        'attempts': attempts,
        'can_attempt': can_attempt,
        'remaining_attempts': quiz.max_attempts - completed_attempts,
        'best_attempt': best_attempt
    }
    
    return render(request, 'assessments/quiz_detail.html', context)


@login_required
def start_quiz(request, slug):
    """Start a new quiz attempt."""
    quiz = get_quiz_by_slug(slug)
    
    # Check remaining attempts
    completed_attempts = QuizAttempt.objects.filter(
        user=request.user,
        quiz=quiz,
        status='completed'
    ).count()
    
    if completed_attempts >= quiz.max_attempts:
        messages.error(request, 'You have reached the maximum number of attempts for this quiz.')
        return redirect('assessments:quiz_detail', slug=slug)
    
    # Create new attempt
    attempt = QuizAttempt.objects.create(
        user=request.user,
        quiz=quiz,
        attempt_number=completed_attempts + 1
    )
    
    # Get questions and shuffle if needed
    questions = list(quiz.questions.all())
    if quiz.shuffle_questions:
        random.shuffle(questions)
    
    attempt.question_order = [q.id for q in questions]
    attempt.save()
    
    return redirect('assessments:take_quiz', attempt_id=attempt.id)


@login_required
def submit_quiz(request, slug):
    """Submit all quiz answers at once."""
    if request.method != 'POST':
        return redirect('assessments:quiz_detail', slug=slug)
    
    quiz = get_quiz_by_slug(slug)
    
    # Get the user's in-progress attempt or create one
    attempt = QuizAttempt.objects.filter(
        user=request.user,
        quiz=quiz,
        status='in_progress'
    ).first()
    
    if not attempt:
        # Create a new attempt
        completed_attempts = QuizAttempt.objects.filter(
            user=request.user,
            quiz=quiz,
            status='completed'
        ).count()
        
        if completed_attempts >= quiz.max_attempts:
            messages.error(request, 'You have reached the maximum number of attempts for this quiz.')
            return redirect('assessments:quiz_detail', slug=slug)
        
        attempt = QuizAttempt.objects.create(
            user=request.user,
            quiz=quiz,
            attempt_number=completed_attempts + 1
        )
    
    # Process all answers from the form
    for question in quiz.questions.all():
        field_name = f'question_{question.id}'
        answer_id = request.POST.get(field_name)
        
        if answer_id:
            response, created = QuestionResponse.objects.get_or_create(
                attempt=attempt,
                question=question
            )
            
            try:
                selected_answer = Answer.objects.get(id=answer_id)
                response.selected_answers.set([selected_answer])
                
                # Check if correct
                response.is_correct = selected_answer.is_correct
                response.points_earned = question.points if response.is_correct else 0
                response.save()
            except Answer.DoesNotExist:
                pass
    
    # Calculate final score
    responses = attempt.responses.all()
    total_points = sum(r.points_earned for r in responses)
    max_points = sum(q.points for q in quiz.questions.all())
    
    attempt.score = total_points
    attempt.max_score = max_points
    attempt.percentage = (total_points / max_points * 100) if max_points > 0 else 0
    attempt.passed = attempt.percentage >= quiz.passing_score
    attempt.status = 'completed'
    attempt.completed_at = timezone.now()
    attempt.time_taken = int((attempt.completed_at - attempt.started_at).total_seconds())
    attempt.save()
    
    messages.success(request, f'Quiz submitted! You scored {attempt.percentage:.0f}%')
    return redirect('assessments:quiz_results', attempt_id=attempt.id)


@login_required
def take_quiz(request, attempt_id):
    """Take a quiz (question by question)."""
    attempt = get_object_or_404(
        QuizAttempt, 
        id=attempt_id, 
        user=request.user,
        status='in_progress'
    )
    
    # Get questions in order
    question_ids = attempt.question_order or list(
        attempt.quiz.questions.values_list('id', flat=True)
    )
    
    # Find current question (first unanswered)
    answered_ids = set(attempt.responses.values_list('question_id', flat=True))
    current_question = None
    current_index = 0
    
    for i, qid in enumerate(question_ids):
        if qid not in answered_ids:
            current_question = Question.objects.get(id=qid)
            current_index = i
            break
    
    # If all questions answered, redirect to review
    if current_question is None:
        return redirect('assessments:review_quiz', attempt_id=attempt.id)
    
    # Get answers for multiple choice
    answers = list(current_question.answers.all())
    if attempt.quiz.shuffle_questions:
        random.shuffle(answers)
    
    # Calculate progress
    progress = int((len(answered_ids) / len(question_ids)) * 100)
    
    # Time remaining (if timed)
    time_remaining = None
    if attempt.quiz.time_limit:
        elapsed = (timezone.now() - attempt.started_at).total_seconds()
        time_remaining = max(0, (attempt.quiz.time_limit * 60) - elapsed)
        
        if time_remaining <= 0:
            attempt.status = 'timed_out'
            attempt.save()
            return redirect('assessments:quiz_results', attempt_id=attempt.id)
    
    context = {
        'attempt': attempt,
        'question': current_question,
        'answers': answers,
        'question_number': current_index + 1,
        'total_questions': len(question_ids),
        'progress': progress,
        'time_remaining': time_remaining
    }
    
    return render(request, 'assessments/take_quiz.html', context)


@login_required
def submit_answer(request, attempt_id, question_id):
    """Submit an answer for a question."""
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    attempt = get_object_or_404(
        QuizAttempt, 
        id=attempt_id, 
        user=request.user,
        status='in_progress'
    )
    
    question = get_object_or_404(Question, id=question_id)
    
    # Create or update response
    response, created = QuestionResponse.objects.get_or_create(
        attempt=attempt,
        question=question
    )
    
    # Handle different question types
    if question.question_type in ['multiple_choice', 'true_false']:
        selected_ids = request.POST.getlist('answers')
        response.selected_answers.set(Answer.objects.filter(id__in=selected_ids))
        
        # Check if correct
        correct_ids = set(question.answers.filter(is_correct=True).values_list('id', flat=True))
        selected_set = set(map(int, selected_ids))
        response.is_correct = correct_ids == selected_set
        
    elif question.question_type == 'short_answer':
        response.text_response = request.POST.get('text_response', '')
        # AI will evaluate later, or simple keyword matching
        response.is_correct = None  # To be evaluated
        
    elif question.question_type == 'fill_blank':
        response.text_response = request.POST.get('text_response', '')
        # Check against correct answer
        correct_answer = question.answers.filter(is_correct=True).first()
        if correct_answer:
            response.is_correct = response.text_response.strip().lower() == correct_answer.answer_text.strip().lower()
    
    # Calculate points
    if response.is_correct:
        response.points_earned = question.points
    elif response.is_correct is False:
        response.points_earned = 0
    
    response.save()
    
    # Check if quiz is complete
    question_ids = attempt.question_order or list(
        attempt.quiz.questions.values_list('id', flat=True)
    )
    answered_count = attempt.responses.count()
    
    if answered_count >= len(question_ids):
        # Complete the quiz
        return JsonResponse({
            'success': True,
            'complete': True,
            'redirect': f'/assessments/quiz/{attempt.id}/review/'
        })
    
    return JsonResponse({
        'success': True,
        'complete': False,
        'is_correct': response.is_correct,
        'points_earned': response.points_earned
    })


@login_required
def review_quiz(request, attempt_id):
    """Review answers before final submission."""
    attempt = get_object_or_404(
        QuizAttempt, 
        id=attempt_id, 
        user=request.user,
        status='in_progress'
    )
    
    # Get all responses
    responses = attempt.responses.select_related('question').all()
    
    question_ids = attempt.question_order or list(
        attempt.quiz.questions.values_list('id', flat=True)
    )
    
    # Build review data
    review_data = []
    for i, qid in enumerate(question_ids):
        question = Question.objects.get(id=qid)
        response = responses.filter(question_id=qid).first()
        
        review_data.append({
            'number': i + 1,
            'question': question,
            'response': response,
            'answered': response is not None
        })
    
    context = {
        'attempt': attempt,
        'review_data': review_data,
        'answered_count': responses.count(),
        'total_questions': len(question_ids)
    }
    
    return render(request, 'assessments/review_quiz.html', context)


@login_required
def finish_quiz(request, attempt_id):
    """Finalize quiz and calculate score."""
    if request.method != 'POST':
        return redirect('assessments:review_quiz', attempt_id=attempt_id)
    
    attempt = get_object_or_404(
        QuizAttempt, 
        id=attempt_id, 
        user=request.user,
        status='in_progress'
    )
    
    # Calculate final score
    responses = attempt.responses.all()
    total_points = sum(r.points_earned for r in responses)
    max_points = sum(q.points for q in attempt.quiz.questions.all())
    
    attempt.score = total_points
    attempt.max_score = max_points
    attempt.percentage = (total_points / max_points * 100) if max_points > 0 else 0
    attempt.passed = attempt.percentage >= attempt.quiz.passing_score
    attempt.status = 'completed'
    attempt.completed_at = timezone.now()
    attempt.time_taken = int((attempt.completed_at - attempt.started_at).total_seconds())
    attempt.save()
    
    return redirect('assessments:quiz_results', attempt_id=attempt.id)


@login_required
def quiz_results(request, attempt_id):
    """View quiz results."""
    attempt = get_object_or_404(
        QuizAttempt, 
        id=attempt_id, 
        user=request.user
    )
    
    # Get detailed results
    responses = attempt.responses.select_related('question').prefetch_related(
        'selected_answers', 'question__answers'
    ).all()
    
    question_ids = attempt.question_order or list(
        attempt.quiz.questions.values_list('id', flat=True)
    )
    
    # Build results data
    results_data = []
    for i, qid in enumerate(question_ids):
        question = Question.objects.prefetch_related('answers').get(id=qid)
        response = responses.filter(question_id=qid).first()
        
        results_data.append({
            'number': i + 1,
            'question': question,
            'response': response,
            'correct_answers': question.answers.filter(is_correct=True),
            'selected_answers': response.selected_answers.all() if response else [],
        })
    
    # Performance by topic
    topic_performance = {}
    for result in results_data:
        for tag in result['question'].topic_tags:
            if tag not in topic_performance:
                topic_performance[tag] = {'correct': 0, 'total': 0}
            topic_performance[tag]['total'] += 1
            if result['response'] and result['response'].is_correct:
                topic_performance[tag]['correct'] += 1
    
    context = {
        'attempt': attempt,
        'results_data': results_data,
        'topic_performance': topic_performance,
        'show_answers': attempt.quiz.show_answers
    }
    
    return render(request, 'assessments/quiz_results.html', context)


@login_required
def practice_quiz(request):
    """Generate a practice quiz based on user's weak areas."""
    # Get user's previous responses to identify weak areas
    weak_topics = []
    
    responses = QuestionResponse.objects.filter(
        attempt__user=request.user,
        is_correct=False
    ).select_related('question')
    
    topic_counts = {}
    for response in responses:
        for tag in response.question.topic_tags:
            topic_counts[tag] = topic_counts.get(tag, 0) + 1
    
    # Sort by most incorrect
    weak_topics = sorted(topic_counts.items(), key=lambda x: x[1], reverse=True)[:5]
    weak_topic_names = [t[0] for t in weak_topics]
    
    context = {
        'weak_topics': weak_topics,
    }
    
    return render(request, 'assessments/practice_quiz.html', context)


@login_required
def generate_practice(request):
    """Generate a personalized practice quiz."""
    if request.method != 'POST':
        return redirect('assessments:practice_quiz')
    
    topics = request.POST.getlist('topics')
    difficulty = int(request.POST.get('difficulty', 2))
    question_count = int(request.POST.get('question_count', 10))
    
    # Create practice quiz
    quiz = Quiz.objects.create(
        title=f"Practice Quiz - {timezone.now().strftime('%Y-%m-%d %H:%M')}",
        quiz_type='practice',
        passing_score=60,
        max_attempts=999,
        shuffle_questions=True,
        ai_generated=True
    )
    
    # This would normally use AI to generate questions
    # For now, pull from question bank
    bank_questions = BankQuestion.objects.filter(
        difficulty=difficulty
    )
    
    if topics:
        bank_questions = bank_questions.filter(topic_tags__overlap=topics)
    
    bank_questions = bank_questions[:question_count]
    
    # Create quiz questions from bank
    for i, bq in enumerate(bank_questions):
        question = Question.objects.create(
            quiz=quiz,
            question_type=bq.question_type,
            question_text=bq.question_text,
            explanation=bq.explanation,
            difficulty=bq.difficulty,
            bloom_level=bq.bloom_level,
            topic_tags=bq.topic_tags,
            order=i,
            ai_generated=bq.ai_generated
        )
        
        # Create answers
        for j, ans in enumerate(bq.answers):
            Answer.objects.create(
                question=question,
                answer_text=ans.get('text', ''),
                is_correct=ans.get('is_correct', False),
                order=j
            )
    
    return redirect('assessments:start_quiz', quiz_id=quiz.id)
