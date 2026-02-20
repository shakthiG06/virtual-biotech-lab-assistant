"""
URL patterns for accounts app.
"""
from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    path('', views.landing_page, name='landing'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('onboarding/', views.onboarding_view, name='onboarding'),
    path('profile/', views.profile_view, name='profile'),
    path('settings/', views.settings_view, name='settings'),
    path('goals/add/', views.add_learning_goal, name='add_goal'),
    path('goals/<int:goal_id>/update/', views.update_learning_goal, name='update_goal'),
    path('interests/update/', views.update_interests, name='update_interests'),
]
