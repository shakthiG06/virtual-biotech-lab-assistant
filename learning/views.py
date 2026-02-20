"""
Views for the learning modules system.
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.utils import timezone
from django.db.models import Q, Count, Avg

from .models import (
    Category, Module, Lesson, LearningPath,
    UserModuleProgress, UserLessonProgress, UserLearningPathProgress,
    StudySession
)


@login_required
def dashboard(request):
    """Main dashboard view."""
    user = request.user
    
    # Get user's recent progress
    recent_modules = UserModuleProgress.objects.filter(
        user=user, 
        status='in_progress'
    ).select_related('module', 'module__category')[:4]
    
    # Get recommended modules based on user interests and level
    user_interests = list(user.interests.values_list('topic', flat=True))
    recommended_modules = Module.objects.filter(
        is_published=True,
        difficulty__lte=user.preferred_difficulty + 1
    ).exclude(
        user_progress__user=user,
        user_progress__status='completed'
    )[:6]
    
    # Get featured learning paths
    featured_paths = LearningPath.objects.filter(
        is_published=True, 
        is_featured=True
    )[:3]
    
    # Calculate stats
    completed_modules = UserModuleProgress.objects.filter(
        user=user, 
        status='completed'
    ).count()
    
    total_study_time = user.total_study_time
    current_streak = user.streak_days
    
    # Get categories with progress
    categories = Category.objects.filter(is_active=True)
    
    context = {
        'recent_modules': recent_modules,
        'recommended_modules': recommended_modules,
        'featured_paths': featured_paths,
        'categories': categories,
        'stats': {
            'completed_modules': completed_modules,
            'total_study_time': total_study_time,
            'current_streak': current_streak,
            'xp_points': user.xp_points,
        }
    }
    
    return render(request, 'learning/dashboard.html', context)


@login_required
def explore(request):
    """Explore all available content."""
    categories = Category.objects.filter(is_active=True).prefetch_related(
        'modules'
    )
    
    # Filter parameters
    difficulty = request.GET.get('difficulty')
    category_slug = request.GET.get('category')
    search_query = request.GET.get('q')
    
    modules = Module.objects.filter(is_published=True)
    
    if difficulty:
        modules = modules.filter(difficulty=int(difficulty))
    if category_slug:
        modules = modules.filter(category__slug=category_slug)
    if search_query:
        modules = modules.filter(
            Q(title__icontains=search_query) |
            Q(description__icontains=search_query)
        )
    
    modules = modules.select_related('category').order_by('-is_featured', 'order')
    
    context = {
        'categories': categories,
        'modules': modules,
        'current_filters': {
            'difficulty': difficulty,
            'category': category_slug,
            'search': search_query
        }
    }
    
    return render(request, 'learning/explore.html', context)


@login_required
def category_detail(request, slug):
    """View modules in a specific category."""
    category = get_object_or_404(Category, slug=slug, is_active=True)
    modules = category.modules.filter(is_published=True).order_by('order')
    
    # Get user progress for these modules
    user_progress = {
        p.module_id: p for p in UserModuleProgress.objects.filter(
            user=request.user,
            module__in=modules
        )
    }
    
    context = {
        'category': category,
        'modules': modules,
        'user_progress': user_progress
    }
    
    return render(request, 'learning/category_detail.html', context)


@login_required
def module_detail(request, slug):
    """View module details and lessons."""
    module = get_object_or_404(Module, slug=slug, is_published=True)
    lessons = module.lessons.all().order_by('order')
    
    # Get or create user progress
    progress, created = UserModuleProgress.objects.get_or_create(
        user=request.user,
        module=module,
        defaults={'status': 'not_started'}
    )
    
    # Get lesson progress
    lesson_progress = {
        lp.lesson_id: lp for lp in UserLessonProgress.objects.filter(
            user=request.user,
            lesson__in=lessons
        )
    }
    
    # Calculate completion percentage
    completed_lessons = sum(1 for lp in lesson_progress.values() if lp.is_completed)
    total_lessons = lessons.count()
    completion_pct = int((completed_lessons / total_lessons * 100) if total_lessons > 0 else 0)
    
    # Update progress
    if progress.progress_percentage != completion_pct:
        progress.progress_percentage = completion_pct
        if completion_pct > 0 and progress.status == 'not_started':
            progress.status = 'in_progress'
            progress.started_at = timezone.now()
        if completion_pct == 100:
            progress.status = 'completed'
            progress.completed_at = timezone.now()
        progress.save()
    
    # Related modules
    related_modules = Module.objects.filter(
        category=module.category,
        is_published=True
    ).exclude(id=module.id)[:3]
    
    # Find first lesson and current lesson (next uncompleted)
    first_lesson = lessons.first() if lessons.exists() else None
    current_lesson = first_lesson
    
    # Find the first uncompleted lesson to continue from
    for lesson in lessons:
        lp = lesson_progress.get(lesson.id)
        if not lp or not lp.is_completed:
            current_lesson = lesson
            break
    
    context = {
        'module': module,
        'lessons': lessons,
        'progress': progress,
        'user_progress': progress,  # Alias for template compatibility
        'lesson_progress': lesson_progress,
        'completion_pct': completion_pct,
        'related_modules': related_modules,
        'first_lesson': first_lesson,
        'current_lesson': current_lesson,
    }
    
    return render(request, 'learning/module_detail.html', context)


@login_required
def lesson_view(request, module_slug, lesson_slug):
    """View and interact with a lesson."""
    module = get_object_or_404(Module, slug=module_slug, is_published=True)
    lesson = get_object_or_404(Lesson, module=module, slug=lesson_slug)
    
    # Get or create progress
    progress, created = UserLessonProgress.objects.get_or_create(
        user=request.user,
        lesson=lesson
    )
    
    # Start study session
    session = StudySession.objects.create(
        user=request.user,
        module=module,
        lesson=lesson
    )
    
    # Get navigation
    lessons = list(module.lessons.order_by('order'))
    current_index = next(i for i, l in enumerate(lessons) if l.id == lesson.id)
    prev_lesson = lessons[current_index - 1] if current_index > 0 else None
    next_lesson = lessons[current_index + 1] if current_index < len(lessons) - 1 else None
    
    context = {
        'module': module,
        'lesson': lesson,
        'progress': progress,
        'session_id': session.id,
        'prev_lesson': prev_lesson,
        'next_lesson': next_lesson,
        'lesson_number': current_index + 1,
        'total_lessons': len(lessons)
    }
    
    return render(request, 'learning/lesson_view.html', context)


@login_required
def complete_lesson(request, module_slug, lesson_slug):
    """Mark a lesson as completed."""
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    lesson = get_object_or_404(Lesson, slug=lesson_slug, module__slug=module_slug)
    progress, created = UserLessonProgress.objects.get_or_create(
        user=request.user,
        lesson=lesson
    )
    
    progress.is_completed = True
    progress.completion_date = timezone.now()
    progress.save()
    
    # Update module progress
    module = lesson.module
    total_lessons = module.lessons.count()
    completed_lessons = UserLessonProgress.objects.filter(
        user=request.user,
        lesson__module=module,
        is_completed=True
    ).count()
    
    module_progress, _ = UserModuleProgress.objects.get_or_create(
        user=request.user,
        module=module
    )
    module_progress.progress_percentage = int((completed_lessons / total_lessons * 100) if total_lessons > 0 else 0)
    
    if module_progress.progress_percentage == 100:
        module_progress.status = 'completed'
        module_progress.completed_at = timezone.now()
    else:
        module_progress.status = 'in_progress'
    
    module_progress.save()
    
    # Update user study time
    request.user.total_study_time += lesson.estimated_duration
    request.user.save()
    
    # Redirect back to the lesson view
    from django.contrib import messages
    messages.success(request, f'Lesson "{lesson.title}" marked as complete!')
    return redirect('learning:lesson_view', module_slug=module_slug, lesson_slug=lesson_slug)


@login_required
def learning_paths(request):
    """View all learning paths."""
    paths = LearningPath.objects.filter(is_published=True).order_by('-is_featured', 'title')
    
    # Get user progress
    user_progress = {
        p.learning_path_id: p for p in UserLearningPathProgress.objects.filter(
            user=request.user
        )
    }
    
    context = {
        'paths': paths,
        'user_progress': user_progress
    }
    
    return render(request, 'learning/learning_paths.html', context)


@login_required
def learning_path_detail(request, slug):
    """View learning path details."""
    path = get_object_or_404(LearningPath, slug=slug, is_published=True)
    path_modules = path.learningpathmodule_set.select_related('module').order_by('order')
    
    # Get or create user progress
    progress, created = UserLearningPathProgress.objects.get_or_create(
        user=request.user,
        learning_path=path
    )
    
    # Calculate progress
    module_ids = [pm.module_id for pm in path_modules]
    completed_modules = UserModuleProgress.objects.filter(
        user=request.user,
        module_id__in=module_ids,
        status='completed'
    ).count()
    
    progress_pct = int((completed_modules / len(module_ids) * 100) if module_ids else 0)
    
    if progress.progress_percentage != progress_pct:
        progress.progress_percentage = progress_pct
        if progress_pct == 100:
            progress.is_completed = True
            progress.completed_at = timezone.now()
        progress.save()
    
    context = {
        'path': path,
        'path_modules': path_modules,
        'progress': progress,
        'progress_pct': progress_pct
    }
    
    return render(request, 'learning/learning_path_detail.html', context)


@login_required
def bookmark_module(request, module_id):
    """Toggle module bookmark."""
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    module = get_object_or_404(Module, id=module_id)
    progress, created = UserModuleProgress.objects.get_or_create(
        user=request.user,
        module=module
    )
    
    progress.is_bookmarked = not progress.is_bookmarked
    progress.save()
    
    return JsonResponse({
        'success': True,
        'is_bookmarked': progress.is_bookmarked
    })


@login_required
def bookmarks(request):
    """View bookmarked modules."""
    bookmarked = UserModuleProgress.objects.filter(
        user=request.user,
        is_bookmarked=True
    ).select_related('module', 'module__category')
    
    context = {
        'bookmarked_modules': bookmarked
    }
    
    return render(request, 'learning/bookmarks.html', context)


@login_required
def save_notes(request, lesson_id):
    """Save user notes for a lesson."""
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    lesson = get_object_or_404(Lesson, id=lesson_id)
    progress, created = UserLessonProgress.objects.get_or_create(
        user=request.user,
        lesson=lesson
    )
    
    progress.notes = request.POST.get('notes', '')
    progress.save()
    
    return JsonResponse({'success': True})


@login_required
def end_session(request, session_id):
    """End a study session and record duration."""
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    session = get_object_or_404(StudySession, id=session_id, user=request.user)
    session.ended_at = timezone.now()
    session.duration = int((session.ended_at - session.started_at).total_seconds() / 60)
    session.save()
    
    # Update user's total study time
    request.user.total_study_time += session.duration
    request.user.save()
    
    return JsonResponse({'success': True, 'duration': session.duration})
