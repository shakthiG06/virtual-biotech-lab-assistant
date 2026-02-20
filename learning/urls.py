"""
URL patterns for learning app.
"""
from django.urls import path
from . import views

app_name = 'learning'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('explore/', views.explore, name='explore'),
    path('paths/', views.learning_paths, name='learning_paths'),
    path('paths/<slug:slug>/', views.learning_path_detail, name='learning_path_detail'),
    path('bookmarks/', views.bookmarks, name='bookmarks'),
    path('category/<slug:slug>/', views.category_detail, name='category_detail'),
    path('module/<slug:slug>/', views.module_detail, name='module_detail'),
    path('module/<slug:module_slug>/lesson/<slug:lesson_slug>/', views.lesson_view, name='lesson_view'),
    
    # API endpoints
    path('module/<slug:module_slug>/lesson/<slug:lesson_slug>/complete/', views.complete_lesson, name='complete_lesson'),
    path('api/lesson/<int:lesson_id>/notes/', views.save_notes, name='save_notes'),
    path('api/module/<int:module_id>/bookmark/', views.bookmark_module, name='bookmark_module'),
    path('api/session/<int:session_id>/end/', views.end_session, name='end_session'),
]
