"""
Admin configuration for analytics app.
"""
from django.contrib import admin
from .models import DailyProgress, WeeklyReport, TopicMastery, LearningStreak, Achievement, UserAchievement


@admin.register(DailyProgress)
class DailyProgressAdmin(admin.ModelAdmin):
    list_display = ['user', 'date', 'study_time', 'lessons_completed', 'quizzes_taken', 'xp_earned']
    list_filter = ['date', 'goal_achieved']
    search_fields = ['user__email']


@admin.register(WeeklyReport)
class WeeklyReportAdmin(admin.ModelAdmin):
    list_display = ['user', 'week_start', 'total_study_time', 'lessons_completed', 'average_quiz_score']
    search_fields = ['user__email']


@admin.register(TopicMastery)
class TopicMasteryAdmin(admin.ModelAdmin):
    list_display = ['user', 'topic', 'mastery_level', 'mastery_score', 'questions_attempted']
    list_filter = ['mastery_level']
    search_fields = ['user__email', 'topic']


@admin.register(LearningStreak)
class LearningStreakAdmin(admin.ModelAdmin):
    list_display = ['user', 'current_streak', 'longest_streak', 'last_activity_date']
    search_fields = ['user__email']


@admin.register(Achievement)
class AchievementAdmin(admin.ModelAdmin):
    list_display = ['name', 'achievement_type', 'xp_reward', 'is_active']
    list_filter = ['achievement_type', 'is_active']


@admin.register(UserAchievement)
class UserAchievementAdmin(admin.ModelAdmin):
    list_display = ['user', 'achievement', 'earned_at']
    list_filter = ['achievement']
    search_fields = ['user__email']
