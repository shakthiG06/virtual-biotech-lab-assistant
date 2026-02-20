"""
URL patterns for analytics app.
"""
from django.urls import path
from . import views

app_name = 'analytics'

urlpatterns = [
    path('', views.analytics_dashboard, name='dashboard'),
    path('timeline/', views.progress_timeline, name='timeline'),
    path('topics/', views.topic_analysis, name='topics'),
    path('achievements/', views.achievements_view, name='achievements'),
    path('reports/', views.weekly_report_view, name='reports'),
    
    # API endpoints
    path('api/progress/', views.get_progress_data, name='api_progress'),
    path('api/mastery/', views.get_topic_mastery_data, name='api_mastery'),
    path('api/quiz-performance/', views.get_quiz_performance_data, name='api_quiz_performance'),
]
