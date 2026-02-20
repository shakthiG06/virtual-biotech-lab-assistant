"""
Views for AI engine functionality.
"""
import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone

from .models import ChatSession, ChatMessage, GeneratedContent, LearningRecommendation, ConceptExplanation
from .services import bio_mentor_ai


@login_required
def ai_tutor(request):
    """AI Tutor chat interface."""
    # Get or create active chat session
    session = ChatSession.objects.filter(
        user=request.user,
        is_active=True
    ).first()
    
    if not session:
        session = ChatSession.objects.create(
            user=request.user,
            title='New Chat Session'
        )
    
    # Get recent sessions
    recent_sessions = ChatSession.objects.filter(
        user=request.user
    ).order_by('-updated_at')[:10]
    
    context = {
        'session': session,
        'recent_sessions': recent_sessions,
        'ai_available': bio_mentor_ai.is_available()
    }
    
    return render(request, 'ai_engine/tutor.html', context)


@login_required
def new_chat_session(request):
    """Create a new chat session."""
    # Deactivate current session
    ChatSession.objects.filter(user=request.user, is_active=True).update(is_active=False)
    
    # Create new session
    session = ChatSession.objects.create(
        user=request.user,
        title='New Chat Session'
    )
    
    return redirect('ai_engine:tutor')


@login_required
def load_chat_session(request, session_id):
    """Load a specific chat session."""
    # Deactivate all sessions
    ChatSession.objects.filter(user=request.user, is_active=True).update(is_active=False)
    
    # Activate selected session
    session = get_object_or_404(ChatSession, id=session_id, user=request.user)
    session.is_active = True
    session.save()
    
    return redirect('ai_engine:tutor')


@login_required
@require_http_methods(["POST"])
def send_message(request):
    """Send a message to the AI tutor."""
    session_id = request.POST.get('session_id')
    message_content = request.POST.get('message', '').strip()
    
    if not message_content:
        return JsonResponse({'error': 'Message cannot be empty'}, status=400)
    
    session = get_object_or_404(ChatSession, id=session_id, user=request.user)
    
    # Save user message
    user_message = ChatMessage.objects.create(
        session=session,
        role='user',
        content=message_content
    )
    
    # Get conversation history (last 10 messages for context)
    history = list(session.messages.order_by('-created_at')[:10])
    history.reverse()
    
    messages = [
        {'role': msg.role, 'content': msg.content}
        for msg in history
    ]
    
    # Get AI response
    result = bio_mentor_ai.chat(
        messages=messages,
        user_level=request.user.level_display.lower()
    )
    
    # Save AI response
    ai_message = ChatMessage.objects.create(
        session=session,
        role='assistant',
        content=result['content'],
        tokens_used=result.get('tokens_used', 0)
    )
    
    # Update session
    session.updated_at = timezone.now()
    
    # Generate title from first message if new session
    if session.messages.count() <= 2:
        session.title = message_content[:50] + ('...' if len(message_content) > 50 else '')
    
    session.save()
    
    return JsonResponse({
        'success': True,
        'message': {
            'id': ai_message.id,
            'content': ai_message.content,
            'created_at': ai_message.created_at.isoformat()
        }
    })


@login_required
@require_http_methods(["POST"])
def rate_message(request, message_id):
    """Rate an AI message as helpful or not."""
    message = get_object_or_404(
        ChatMessage, 
        id=message_id, 
        session__user=request.user,
        role='assistant'
    )
    
    helpful = request.POST.get('helpful') == 'true'
    message.was_helpful = helpful
    message.save()
    
    return JsonResponse({'success': True})


@login_required
def explain_concept(request):
    """Get AI explanation for a concept."""
    term = request.GET.get('term', '').strip()
    
    if not term:
        return JsonResponse({'error': 'Term is required'}, status=400)
    
    # Check if we have a cached explanation
    explanation = ConceptExplanation.objects.filter(term__iexact=term).first()
    
    user_level = request.user.level_display.lower()
    
    if explanation:
        # Return cached explanation based on user level
        level_map = {
            'beginner': explanation.beginner_explanation,
            'intermediate': explanation.intermediate_explanation,
            'advanced': explanation.advanced_explanation,
            'expert': explanation.advanced_explanation
        }
        content = level_map.get(user_level, explanation.intermediate_explanation)
        
        return JsonResponse({
            'success': True,
            'term': explanation.term,
            'explanation': content,
            'related_terms': explanation.related_terms,
            'examples': explanation.examples,
            'cached': True
        })
    
    # Generate new explanation
    result = bio_mentor_ai.explain_concept(term, user_level)
    
    if result['success']:
        return JsonResponse({
            'success': True,
            'term': term,
            'explanation': result['content'],
            'cached': False
        })
    
    return JsonResponse({
        'success': False,
        'error': 'Could not generate explanation'
    })


@login_required
@require_http_methods(["POST"])
def generate_quiz(request):
    """Generate quiz questions using AI."""
    topic = request.POST.get('topic', '')
    count = int(request.POST.get('count', 5))
    difficulty = int(request.POST.get('difficulty', 2))
    
    result = bio_mentor_ai.generate_quiz_questions(
        topic=topic,
        count=count,
        difficulty=difficulty
    )
    
    if result['success'] and 'questions' in result:
        # Log generated content
        GeneratedContent.objects.create(
            content_type='quiz',
            prompt=f"Generate {count} questions about {topic}",
            generated_text=json.dumps(result['questions']),
            tokens_used=result.get('tokens_used', 0),
            user=request.user
        )
        
        return JsonResponse({
            'success': True,
            'questions': result['questions']
        })
    
    return JsonResponse({
        'success': False,
        'error': 'Could not generate questions'
    })


@login_required
@require_http_methods(["POST"])
def generate_learning_path(request):
    """Generate a personalized learning path."""
    goal = request.POST.get('goal', '')
    available_time = int(request.POST.get('time', 20))
    
    # Get user's current knowledge from completed modules
    completed_topics = list(request.user.module_progress.filter(
        status='completed'
    ).values_list('module__title', flat=True))
    
    result = bio_mentor_ai.generate_learning_path(
        goal=goal,
        current_knowledge=completed_topics,
        available_time=available_time
    )
    
    if result['success'] and result.get('path'):
        return JsonResponse({
            'success': True,
            'path': result['path']
        })
    
    return JsonResponse({
        'success': False,
        'error': 'Could not generate learning path'
    })


@login_required
def recommendations(request):
    """Get AI-powered learning recommendations."""
    # Get user's performance data
    from assessments.models import QuizAttempt
    from learning.models import UserModuleProgress
    
    # Calculate performance metrics
    quiz_attempts = QuizAttempt.objects.filter(
        user=request.user,
        status='completed'
    ).order_by('-completed_at')[:20]
    
    # Topic performance from quizzes
    topic_scores = {}
    for attempt in quiz_attempts:
        for response in attempt.responses.all():
            for tag in response.question.topic_tags:
                if tag not in topic_scores:
                    topic_scores[tag] = {'correct': 0, 'total': 0}
                topic_scores[tag]['total'] += 1
                if response.is_correct:
                    topic_scores[tag]['correct'] += 1
    
    # Identify weak and strong areas
    weak_areas = []
    strong_areas = []
    for topic, scores in topic_scores.items():
        rate = scores['correct'] / scores['total'] if scores['total'] > 0 else 0
        if rate < 0.6:
            weak_areas.append(topic)
        elif rate > 0.8:
            strong_areas.append(topic)
    
    # Get completed topics
    completed = list(UserModuleProgress.objects.filter(
        user=request.user,
        status='completed'
    ).values_list('module__title', flat=True))
    
    performance_data = {
        'topics_studied': completed,
        'weak_areas': weak_areas[:5],
        'strong_areas': strong_areas[:5],
        'study_time': request.user.total_study_time / 60,  # Convert to hours
        'quiz_scores': {t: s['correct']/s['total']*100 for t, s in topic_scores.items() if s['total'] > 0}
    }
    
    # Get AI recommendations
    recommendations_list = bio_mentor_ai.get_study_recommendations(performance_data)
    
    # Save recommendations
    for rec in recommendations_list:
        LearningRecommendation.objects.create(
            user=request.user,
            recommendation_type=rec.get('type', 'topic'),
            title=rec.get('title', ''),
            description=rec.get('description', ''),
            priority=rec.get('priority', 5)
        )
    
    # Return active recommendations
    active_recommendations = LearningRecommendation.objects.filter(
        user=request.user,
        is_dismissed=False,
        is_completed=False
    ).order_by('-priority')[:10]
    
    return JsonResponse({
        'success': True,
        'recommendations': list(active_recommendations.values(
            'id', 'recommendation_type', 'title', 'description', 'priority'
        ))
    })


@login_required
@require_http_methods(["POST"])
def dismiss_recommendation(request, rec_id):
    """Dismiss a recommendation."""
    rec = get_object_or_404(LearningRecommendation, id=rec_id, user=request.user)
    rec.is_dismissed = True
    rec.save()
    
    return JsonResponse({'success': True})
