"""
Views for analytics and progress tracking.
"""
from datetime import date, timedelta
from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.db.models import Sum, Avg, Count
from django.utils import timezone

from .models import DailyProgress, WeeklyReport, TopicMastery, LearningStreak, Achievement, UserAchievement
from learning.models import UserModuleProgress, UserLessonProgress, StudySession
from assessments.models import QuizAttempt, QuestionResponse


@login_required
def analytics_dashboard(request):
    """Main analytics dashboard."""
    user = request.user
    today = date.today()
    
    # Get or create today's progress
    daily_progress, _ = DailyProgress.objects.get_or_create(
        user=user,
        date=today
    )
    
    # Weekly stats (last 7 days)
    week_ago = today - timedelta(days=7)
    weekly_progress = DailyProgress.objects.filter(
        user=user,
        date__gte=week_ago
    ).aggregate(
        total_time=Sum('study_time'),
        total_lessons=Sum('lessons_completed'),
        total_quizzes=Sum('quizzes_taken'),
        total_questions=Sum('questions_answered'),
        total_correct=Sum('correct_answers'),
        total_xp=Sum('xp_earned')
    )
    
    # Calculate weekly accuracy
    if weekly_progress['total_questions'] and weekly_progress['total_questions'] > 0:
        weekly_accuracy = round(
            weekly_progress['total_correct'] / weekly_progress['total_questions'] * 100, 1
        )
    else:
        weekly_accuracy = 0
    
    # Module completion stats
    module_stats = UserModuleProgress.objects.filter(user=user).aggregate(
        total=Count('id'),
        completed=Count('id', filter=models.Q(status='completed')),
        in_progress=Count('id', filter=models.Q(status='in_progress'))
    )
    
    # Quiz performance
    quiz_stats = QuizAttempt.objects.filter(
        user=user,
        status='completed'
    ).aggregate(
        total=Count('id'),
        avg_score=Avg('percentage'),
        passed=Count('id', filter=models.Q(passed=True))
    )
    
    # Streak data
    streak_data, _ = LearningStreak.objects.get_or_create(user=user)
    
    # Recent achievements
    recent_achievements = UserAchievement.objects.filter(user=user).order_by('-earned_at')[:5]
    
    # Topic mastery overview
    topic_mastery = TopicMastery.objects.filter(user=user).order_by('-mastery_score')[:10]
    
    context = {
        'daily_progress': daily_progress,
        'weekly_progress': weekly_progress,
        'weekly_accuracy': weekly_accuracy,
        'module_stats': module_stats,
        'quiz_stats': quiz_stats,
        'streak_data': streak_data,
        'recent_achievements': recent_achievements,
        'topic_mastery': topic_mastery
    }
    
    return render(request, 'analytics/dashboard.html', context)


@login_required
def progress_timeline(request):
    """View progress over time."""
    user = request.user
    
    # Get date range from request or default to last 30 days
    days = int(request.GET.get('days', 30))
    end_date = date.today()
    start_date = end_date - timedelta(days=days)
    
    # Get daily progress data
    progress_data = DailyProgress.objects.filter(
        user=user,
        date__range=[start_date, end_date]
    ).order_by('date')
    
    # Format for chart
    chart_data = {
        'labels': [],
        'study_time': [],
        'lessons': [],
        'accuracy': []
    }
    
    for entry in progress_data:
        chart_data['labels'].append(entry.date.strftime('%b %d'))
        chart_data['study_time'].append(entry.study_time)
        chart_data['lessons'].append(entry.lessons_completed)
        chart_data['accuracy'].append(entry.accuracy)
    
    context = {
        'progress_data': progress_data,
        'chart_data': chart_data,
        'days': days
    }
    
    return render(request, 'analytics/progress_timeline.html', context)


@login_required
def topic_analysis(request):
    """Detailed topic performance analysis."""
    user = request.user
    
    # Get all topic mastery data
    mastery_data = TopicMastery.objects.filter(user=user)
    
    # Get quiz performance by topic
    topic_performance = {}
    
    responses = QuestionResponse.objects.filter(
        attempt__user=user,
        attempt__status='completed'
    ).select_related('question')
    
    for response in responses:
        for tag in response.question.topic_tags:
            if tag not in topic_performance:
                topic_performance[tag] = {
                    'total': 0,
                    'correct': 0,
                    'total_time': 0
                }
            topic_performance[tag]['total'] += 1
            if response.is_correct:
                topic_performance[tag]['correct'] += 1
            topic_performance[tag]['total_time'] += response.time_spent
    
    # Calculate percentages and sort
    topic_stats = []
    for topic, data in topic_performance.items():
        accuracy = round(data['correct'] / data['total'] * 100, 1) if data['total'] > 0 else 0
        topic_stats.append({
            'topic': topic,
            'total_questions': data['total'],
            'correct': data['correct'],
            'accuracy': accuracy,
            'avg_time': round(data['total_time'] / data['total'], 1) if data['total'] > 0 else 0
        })
    
    topic_stats.sort(key=lambda x: x['accuracy'], reverse=True)
    
    context = {
        'mastery_data': mastery_data,
        'topic_stats': topic_stats,
        'strong_topics': topic_stats[:5],
        'weak_topics': sorted(topic_stats, key=lambda x: x['accuracy'])[:5]
    }
    
    return render(request, 'analytics/topic_analysis.html', context)


@login_required
def achievements_view(request):
    """View all achievements."""
    user = request.user
    
    # Get user's achievements
    earned = set(UserAchievement.objects.filter(user=user).values_list('achievement_id', flat=True))
    
    # Get all achievements
    all_achievements = Achievement.objects.filter(is_active=True)
    
    achievements_data = []
    for achievement in all_achievements:
        user_achievement = UserAchievement.objects.filter(
            user=user,
            achievement=achievement
        ).first()
        
        achievements_data.append({
            'achievement': achievement,
            'earned': achievement.id in earned,
            'user_achievement': user_achievement,
            'earned_at': user_achievement.earned_at if user_achievement else None
        })
    
    # Categorize
    categories = {}
    for item in achievements_data:
        cat = item['achievement'].achievement_type
        if cat not in categories:
            categories[cat] = []
        categories[cat].append(item)
    
    context = {
        'achievements_data': achievements_data,
        'categories': categories,
        'total_earned': len(earned),
        'total_available': all_achievements.count()
    }
    
    return render(request, 'analytics/achievements.html', context)


@login_required
def weekly_report_view(request):
    """View weekly reports."""
    user = request.user
    
    # Get recent weekly reports
    reports = WeeklyReport.objects.filter(user=user).order_by('-week_start')[:12]
    
    # Generate current week report if not exists
    today = date.today()
    week_start = today - timedelta(days=today.weekday())
    
    current_report, created = WeeklyReport.objects.get_or_create(
        user=user,
        week_start=week_start,
        defaults={'week_end': week_start + timedelta(days=6)}
    )
    
    if created:
        # Populate report data
        daily_data = DailyProgress.objects.filter(
            user=user,
            date__range=[week_start, week_start + timedelta(days=6)]
        ).aggregate(
            total_time=Sum('study_time'),
            lessons=Sum('lessons_completed'),
            quizzes=Sum('quizzes_taken')
        )
        
        current_report.total_study_time = daily_data['total_time'] or 0
        current_report.lessons_completed = daily_data['lessons'] or 0
        current_report.quizzes_taken = daily_data['quizzes'] or 0
        
        # Get module completions
        modules_completed = UserModuleProgress.objects.filter(
            user=user,
            completed_at__date__range=[week_start, week_start + timedelta(days=6)]
        ).count()
        current_report.modules_completed = modules_completed
        
        # Average quiz score
        avg_score = QuizAttempt.objects.filter(
            user=user,
            completed_at__date__range=[week_start, week_start + timedelta(days=6)],
            status='completed'
        ).aggregate(avg=Avg('percentage'))
        current_report.average_quiz_score = avg_score['avg'] or 0
        
        current_report.save()
    
    context = {
        'reports': reports,
        'current_report': current_report
    }
    
    return render(request, 'analytics/weekly_report.html', context)


# API Endpoints

@login_required
def get_progress_data(request):
    """API endpoint for progress chart data."""
    user = request.user
    days = int(request.GET.get('days', 30))
    
    end_date = date.today()
    start_date = end_date - timedelta(days=days)
    
    progress = list(DailyProgress.objects.filter(
        user=user,
        date__range=[start_date, end_date]
    ).order_by('date').values('date', 'study_time', 'lessons_completed', 'xp_earned'))
    
    # Fill in missing dates with zeros
    date_set = {p['date'] for p in progress}
    current = start_date
    while current <= end_date:
        if current not in date_set:
            progress.append({
                'date': current,
                'study_time': 0,
                'lessons_completed': 0,
                'xp_earned': 0
            })
        current += timedelta(days=1)
    
    progress.sort(key=lambda x: x['date'])
    
    return JsonResponse({
        'success': True,
        'data': progress
    })


@login_required
def get_topic_mastery_data(request):
    """API endpoint for topic mastery chart."""
    user = request.user
    
    mastery = list(TopicMastery.objects.filter(
        user=user
    ).order_by('-mastery_score')[:10].values(
        'topic', 'mastery_level', 'mastery_score', 'questions_attempted', 'correct_answers'
    ))
    
    return JsonResponse({
        'success': True,
        'data': mastery
    })


@login_required
def get_quiz_performance_data(request):
    """API endpoint for quiz performance trends."""
    user = request.user
    
    attempts = list(QuizAttempt.objects.filter(
        user=user,
        status='completed'
    ).order_by('-completed_at')[:20].values(
        'quiz__title', 'percentage', 'passed', 'completed_at'
    ))
    
    attempts.reverse()  # Chronological order
    
    return JsonResponse({
        'success': True,
        'data': attempts
    })


# Need to import models at the top for aggregate
from django.db import models
