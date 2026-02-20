"""
URL patterns for AI engine.
"""
from django.urls import path
from . import views

app_name = 'ai_engine'

urlpatterns = [
    path('tutor/', views.ai_tutor, name='tutor'),
    path('tutor/new/', views.new_chat_session, name='new_chat'),
    path('tutor/session/<int:session_id>/', views.load_chat_session, name='load_session'),
    path('tutor/send/', views.send_message, name='send_message'),
    path('tutor/rate/<int:message_id>/', views.rate_message, name='rate_message'),
    
    path('explain/', views.explain_concept, name='explain_concept'),
    path('generate/quiz/', views.generate_quiz, name='generate_quiz'),
    path('generate/path/', views.generate_learning_path, name='generate_path'),
    
    path('recommendations/', views.recommendations, name='recommendations'),
    path('recommendations/<int:rec_id>/dismiss/', views.dismiss_recommendation, name='dismiss_recommendation'),
]
