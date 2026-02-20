"""
User models for BioMentor.
Custom user model with additional fields for learning preferences.
"""
from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Custom user model with biotechnology learning profile."""
    
    EDUCATION_LEVELS = [
        ('high_school', 'High School'),
        ('undergraduate', 'Undergraduate'),
        ('graduate', 'Graduate'),
        ('postgraduate', 'Postgraduate'),
        ('professional', 'Professional'),
    ]
    
    LEARNING_STYLES = [
        ('visual', 'Visual Learner'),
        ('auditory', 'Auditory Learner'),
        ('reading', 'Reading/Writing Learner'),
        ('kinesthetic', 'Kinesthetic Learner'),
    ]
    
    email = models.EmailField(unique=True)
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True)
    bio = models.TextField(max_length=500, blank=True)
    
    # Educational profile
    education_level = models.CharField(
        max_length=20, 
        choices=EDUCATION_LEVELS, 
        default='undergraduate'
    )
    institution = models.CharField(max_length=200, blank=True)
    field_of_study = models.CharField(max_length=100, blank=True)
    
    # Learning preferences
    learning_style = models.CharField(
        max_length=20, 
        choices=LEARNING_STYLES, 
        default='visual'
    )
    preferred_difficulty = models.IntegerField(
        default=2,
        help_text="1=Beginner, 2=Intermediate, 3=Advanced, 4=Expert"
    )
    daily_study_goal = models.IntegerField(
        default=30,
        help_text="Daily study goal in minutes"
    )
    
    # Tracking
    total_study_time = models.IntegerField(default=0, help_text="Total study time in minutes")
    streak_days = models.IntegerField(default=0)
    last_active = models.DateTimeField(auto_now=True)
    
    # Onboarding
    onboarding_completed = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'

    def __str__(self):
        return self.email

    def get_full_name(self):
        return f"{self.first_name} {self.last_name}".strip() or self.username

    @property
    def level_display(self):
        """Get user's learning level based on total study time."""
        hours = self.total_study_time / 60
        if hours < 10:
            return "Beginner"
        elif hours < 50:
            return "Intermediate"
        elif hours < 150:
            return "Advanced"
        else:
            return "Expert"

    @property
    def xp_points(self):
        """Calculate XP points based on activities."""
        return self.total_study_time * 2 + self.streak_days * 10


class UserInterest(models.Model):
    """Track user's topic interests for personalized recommendations."""
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='interests')
    topic = models.CharField(max_length=100)
    interest_level = models.IntegerField(default=5)  # 1-10 scale
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['user', 'topic']
        ordering = ['-interest_level']

    def __str__(self):
        return f"{self.user.username} - {self.topic}"


class LearningGoal(models.Model):
    """User's personalized learning goals."""
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='learning_goals')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    target_date = models.DateField(null=True, blank=True)
    is_completed = models.BooleanField(default=False)
    progress = models.IntegerField(default=0)  # 0-100 percentage
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username}: {self.title}"
