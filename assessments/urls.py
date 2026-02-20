"""
URL patterns for assessments app.
"""
from django.urls import path
from . import views

app_name = 'assessments'

urlpatterns = [
    path('', views.quiz_list, name='quiz_list'),
    path('quiz/<slug:slug>/', views.quiz_detail, name='quiz_detail'),
    path('quiz/<slug:slug>/start/', views.start_quiz, name='start_quiz'),
    path('quiz/<slug:slug>/submit/', views.submit_quiz, name='submit_quiz'),
    path('attempt/<int:attempt_id>/take/', views.take_quiz, name='take_quiz'),
    path('attempt/<int:attempt_id>/review/', views.review_quiz, name='review_quiz'),
    path('attempt/<int:attempt_id>/finish/', views.finish_quiz, name='finish_quiz'),
    path('attempt/<int:attempt_id>/results/', views.quiz_results, name='quiz_results'),
    
    # API
    path('api/quiz/<int:attempt_id>/question/<int:question_id>/submit/', views.submit_answer, name='submit_answer'),
    
    # Practice
    path('practice/', views.practice_quiz, name='practice_quiz'),
    path('practice/generate/', views.generate_practice, name='generate_practice'),
]
