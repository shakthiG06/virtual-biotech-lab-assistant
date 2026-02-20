"""
Views for user authentication and profile management.
"""
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_http_methods
from django.http import JsonResponse

from .models import User, UserInterest, LearningGoal
from .forms import (
    UserRegistrationForm, UserLoginForm, UserProfileForm, 
    OnboardingForm, LearningGoalForm
)


def landing_page(request):
    """Landing page for the platform."""
    if request.user.is_authenticated:
        return redirect('learning:dashboard')
    return render(request, 'accounts/landing.html')


@require_http_methods(["GET", "POST"])
def register_view(request):
    """User registration view."""
    if request.user.is_authenticated:
        return redirect('learning:dashboard')
    
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Welcome to BioMentor! Let\'s personalize your learning experience.')
            return redirect('accounts:onboarding')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = UserRegistrationForm()
    
    return render(request, 'accounts/register.html', {'form': form})


@require_http_methods(["GET", "POST"])
def login_view(request):
    """User login view."""
    if request.user.is_authenticated:
        return redirect('learning:dashboard')
    
    if request.method == 'POST':
        form = UserLoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Welcome back, {user.get_full_name() or user.username}!')
            
            # Redirect to onboarding if not completed
            if not user.onboarding_completed:
                return redirect('accounts:onboarding')
            
            next_url = request.GET.get('next', 'learning:dashboard')
            return redirect(next_url)
        else:
            messages.error(request, 'Invalid credentials. Please try again.')
    else:
        form = UserLoginForm()
    
    return render(request, 'accounts/login.html', {'form': form})


@login_required
def logout_view(request):
    """User logout view."""
    logout(request)
    messages.info(request, 'You have been logged out successfully.')
    return redirect('accounts:login')


@login_required
@require_http_methods(["GET", "POST"])
def onboarding_view(request):
    """Onboarding wizard for new users."""
    if request.user.onboarding_completed:
        return redirect('learning:dashboard')
    
    if request.method == 'POST':
        form = OnboardingForm(request.POST, instance=request.user)
        if form.is_valid():
            user = form.save(commit=False)
            user.onboarding_completed = True
            user.save()
            
            # Save user interests
            interests = request.POST.getlist('interests')
            for topic in interests:
                UserInterest.objects.get_or_create(user=user, topic=topic)
            
            messages.success(request, 'Your profile is set up! Let\'s start learning.')
            return redirect('learning:dashboard')
    else:
        form = OnboardingForm(instance=request.user)
    
    # Available biotech topics for interest selection
    biotech_topics = [
        'Molecular Biology', 'Genetics', 'Bioinformatics', 'Cell Biology',
        'Biochemistry', 'Microbiology', 'Immunology', 'Genomics',
        'Proteomics', 'Biotechnology Applications', 'Genetic Engineering',
        'CRISPR Technology', 'DNA Sequencing', 'Protein Expression',
        'Lab Techniques', 'Bioethics'
    ]
    
    return render(request, 'accounts/onboarding.html', {
        'form': form,
        'biotech_topics': biotech_topics
    })


@login_required
@require_http_methods(["GET", "POST"])
def profile_view(request):
    """User profile view and edit."""
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('accounts:profile')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = UserProfileForm(instance=request.user)
    
    user_interests = request.user.interests.all()
    learning_goals = request.user.learning_goals.all()[:5]
    
    return render(request, 'accounts/profile.html', {
        'form': form,
        'user_interests': user_interests,
        'learning_goals': learning_goals
    })


@login_required
@require_http_methods(["GET", "POST"])
def settings_view(request):
    """User settings view."""
    if request.method == 'POST':
        # Handle settings update
        user = request.user
        user.daily_study_goal = int(request.POST.get('daily_study_goal', 30))
        user.preferred_difficulty = int(request.POST.get('preferred_difficulty', 2))
        user.learning_style = request.POST.get('learning_style', 'visual')
        user.save()
        messages.success(request, 'Settings updated successfully!')
        return redirect('accounts:settings')
    
    return render(request, 'accounts/settings.html')


@login_required
@require_http_methods(["POST"])
def add_learning_goal(request):
    """Add a new learning goal."""
    form = LearningGoalForm(request.POST)
    if form.is_valid():
        goal = form.save(commit=False)
        goal.user = request.user
        goal.save()
        return JsonResponse({'success': True, 'goal_id': goal.id})
    return JsonResponse({'success': False, 'errors': form.errors})


@login_required
@require_http_methods(["POST"])
def update_learning_goal(request, goal_id):
    """Update a learning goal's progress."""
    try:
        goal = LearningGoal.objects.get(id=goal_id, user=request.user)
        progress = int(request.POST.get('progress', 0))
        goal.progress = min(100, max(0, progress))
        goal.is_completed = goal.progress >= 100
        goal.save()
        return JsonResponse({'success': True})
    except LearningGoal.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Goal not found'})


@login_required
@require_http_methods(["POST"])
def update_interests(request):
    """Update user interests."""
    interests = request.POST.getlist('interests')
    
    # Remove old interests not in new list
    request.user.interests.exclude(topic__in=interests).delete()
    
    # Add new interests
    for topic in interests:
        UserInterest.objects.get_or_create(user=request.user, topic=topic)
    
    return JsonResponse({'success': True})
