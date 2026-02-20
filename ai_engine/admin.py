"""
Admin configuration for AI engine.
"""
from django.contrib import admin
from .models import ChatSession, ChatMessage, GeneratedContent, LearningRecommendation, ConceptExplanation


class ChatMessageInline(admin.TabularInline):
    model = ChatMessage
    extra = 0
    readonly_fields = ['role', 'content', 'tokens_used', 'created_at']


@admin.register(ChatSession)
class ChatSessionAdmin(admin.ModelAdmin):
    list_display = ['user', 'title', 'topic', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['user__email', 'title']
    inlines = [ChatMessageInline]


@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ['session', 'role', 'was_helpful', 'tokens_used', 'created_at']
    list_filter = ['role', 'was_helpful']
    search_fields = ['content']


@admin.register(GeneratedContent)
class GeneratedContentAdmin(admin.ModelAdmin):
    list_display = ['content_type', 'user', 'model_used', 'tokens_used', 'created_at']
    list_filter = ['content_type', 'model_used']


@admin.register(LearningRecommendation)
class LearningRecommendationAdmin(admin.ModelAdmin):
    list_display = ['user', 'title', 'recommendation_type', 'priority', 'is_dismissed', 'is_completed']
    list_filter = ['recommendation_type', 'is_dismissed', 'is_completed']


@admin.register(ConceptExplanation)
class ConceptExplanationAdmin(admin.ModelAdmin):
    list_display = ['term', 'topic', 'created_at']
    search_fields = ['term', 'topic']
