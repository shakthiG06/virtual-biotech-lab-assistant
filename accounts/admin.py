"""
Admin configuration for accounts app.
"""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, UserInterest, LearningGoal


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['email', 'username', 'first_name', 'last_name', 'education_level', 'is_active']
    list_filter = ['education_level', 'learning_style', 'is_active', 'onboarding_completed']
    search_fields = ['email', 'username', 'first_name', 'last_name']
    ordering = ['-created_at']
    
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Educational Profile', {
            'fields': ('education_level', 'institution', 'field_of_study')
        }),
        ('Learning Preferences', {
            'fields': ('learning_style', 'preferred_difficulty', 'daily_study_goal')
        }),
        ('Progress', {
            'fields': ('total_study_time', 'streak_days', 'onboarding_completed')
        }),
    )


@admin.register(UserInterest)
class UserInterestAdmin(admin.ModelAdmin):
    list_display = ['user', 'topic', 'interest_level', 'created_at']
    list_filter = ['topic']
    search_fields = ['user__email', 'topic']


@admin.register(LearningGoal)
class LearningGoalAdmin(admin.ModelAdmin):
    list_display = ['user', 'title', 'progress', 'is_completed', 'target_date']
    list_filter = ['is_completed']
    search_fields = ['user__email', 'title']
