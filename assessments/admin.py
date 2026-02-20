"""
Admin configuration for assessments app.
"""
from django.contrib import admin
from .models import Quiz, Question, Answer, QuizAttempt, QuestionResponse, QuestionBank, BankQuestion


class AnswerInline(admin.TabularInline):
    model = Answer
    extra = 4


class QuestionInline(admin.TabularInline):
    model = Question
    extra = 1
    fields = ['question_type', 'question_text', 'difficulty', 'points', 'order']


@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    list_display = ['title', 'quiz_type', 'module', 'time_limit', 'passing_score', 'is_active']
    list_filter = ['quiz_type', 'is_active', 'ai_generated']
    search_fields = ['title']
    inlines = [QuestionInline]


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ['quiz', 'question_type', 'difficulty', 'bloom_level', 'points', 'order']
    list_filter = ['quiz', 'question_type', 'difficulty']
    search_fields = ['question_text']
    inlines = [AnswerInline]


@admin.register(QuizAttempt)
class QuizAttemptAdmin(admin.ModelAdmin):
    list_display = ['user', 'quiz', 'status', 'score', 'percentage', 'passed', 'started_at']
    list_filter = ['status', 'passed']
    search_fields = ['user__email', 'quiz__title']


@admin.register(QuestionResponse)
class QuestionResponseAdmin(admin.ModelAdmin):
    list_display = ['attempt', 'question', 'is_correct', 'points_earned']
    list_filter = ['is_correct']


@admin.register(QuestionBank)
class QuestionBankAdmin(admin.ModelAdmin):
    list_display = ['name', 'topic', 'is_active']
    list_filter = ['topic', 'is_active']


@admin.register(BankQuestion)
class BankQuestionAdmin(admin.ModelAdmin):
    list_display = ['bank', 'question_type', 'difficulty', 'usage_count', 'avg_correct_rate']
    list_filter = ['bank', 'difficulty', 'ai_generated']
