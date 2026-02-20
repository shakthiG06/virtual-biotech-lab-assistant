"""
Admin configuration for learning app.
"""
from django.contrib import admin
from .models import (
    Category, Module, Lesson, LearningPath, LearningPathModule,
    UserModuleProgress, UserLessonProgress, UserLearningPathProgress, StudySession
)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'order', 'is_active', 'module_count']
    list_filter = ['is_active']
    search_fields = ['name']
    prepopulated_fields = {'slug': ('name',)}


class LessonInline(admin.TabularInline):
    model = Lesson
    extra = 1
    fields = ['title', 'slug', 'content_type', 'order', 'estimated_duration']


@admin.register(Module)
class ModuleAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'difficulty', 'estimated_duration', 'is_published', 'is_featured']
    list_filter = ['category', 'difficulty', 'is_published', 'is_featured']
    search_fields = ['title', 'description']
    prepopulated_fields = {'slug': ('title',)}
    inlines = [LessonInline]


@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ['title', 'module', 'content_type', 'order', 'estimated_duration', 'ai_generated']
    list_filter = ['module', 'content_type', 'ai_generated']
    search_fields = ['title', 'content']


class LearningPathModuleInline(admin.TabularInline):
    model = LearningPathModule
    extra = 1


@admin.register(LearningPath)
class LearningPathAdmin(admin.ModelAdmin):
    list_display = ['title', 'difficulty', 'estimated_duration', 'is_published', 'is_featured']
    list_filter = ['difficulty', 'is_published', 'is_featured']
    search_fields = ['title', 'description']
    prepopulated_fields = {'slug': ('title',)}
    inlines = [LearningPathModuleInline]


@admin.register(UserModuleProgress)
class UserModuleProgressAdmin(admin.ModelAdmin):
    list_display = ['user', 'module', 'status', 'progress_percentage', 'time_spent', 'last_accessed']
    list_filter = ['status', 'is_bookmarked']
    search_fields = ['user__email', 'module__title']


@admin.register(UserLessonProgress)
class UserLessonProgressAdmin(admin.ModelAdmin):
    list_display = ['user', 'lesson', 'is_completed', 'time_spent', 'rating']
    list_filter = ['is_completed']
    search_fields = ['user__email', 'lesson__title']


@admin.register(StudySession)
class StudySessionAdmin(admin.ModelAdmin):
    list_display = ['user', 'module', 'lesson', 'started_at', 'duration']
    list_filter = ['started_at']
    search_fields = ['user__email']
