"""
Models for analytics and progress tracking.
"""
from django.db import models
from django.conf import settings


class DailyProgress(models.Model):
    """Track daily learning progress."""
    
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='daily_progress')
    date = models.DateField()
    
    # Time tracking
    study_time = models.IntegerField(default=0, help_text="Study time in minutes")
    goal_achieved = models.BooleanField(default=False)
    
    # Activity counts
    lessons_completed = models.IntegerField(default=0)
    quizzes_taken = models.IntegerField(default=0)
    questions_answered = models.IntegerField(default=0)
    correct_answers = models.IntegerField(default=0)
    
    # XP and streaks
    xp_earned = models.IntegerField(default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['user', 'date']
        ordering = ['-date']
        verbose_name_plural = 'Daily Progress'

    def __str__(self):
        return f"{self.user.username} - {self.date}"

    @property
    def accuracy(self):
        if self.questions_answered > 0:
            return round(self.correct_answers / self.questions_answered * 100, 1)
        return 0


class WeeklyReport(models.Model):
    """Weekly learning report."""
    
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='weekly_reports')
    week_start = models.DateField()
    week_end = models.DateField()
    
    # Aggregated stats
    total_study_time = models.IntegerField(default=0)
    lessons_completed = models.IntegerField(default=0)
    modules_completed = models.IntegerField(default=0)
    quizzes_taken = models.IntegerField(default=0)
    average_quiz_score = models.FloatField(default=0)
    
    # Streak
    streak_days = models.IntegerField(default=0)
    
    # Performance
    strongest_topic = models.CharField(max_length=100, blank=True)
    weakest_topic = models.CharField(max_length=100, blank=True)
    
    # AI-generated insights
    insights = models.TextField(blank=True)
    recommendations = models.JSONField(default=list, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['user', 'week_start']
        ordering = ['-week_start']

    def __str__(self):
        return f"{self.user.username} - Week of {self.week_start}"


class TopicMastery(models.Model):
    """Track topic mastery levels."""
    
    MASTERY_LEVELS = [
        (0, 'Not Started'),
        (1, 'Novice'),
        (2, 'Beginner'),
        (3, 'Intermediate'),
        (4, 'Proficient'),
        (5, 'Expert'),
    ]
    
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='topic_mastery')
    topic = models.CharField(max_length=100)
    
    mastery_level = models.IntegerField(choices=MASTERY_LEVELS, default=0)
    mastery_score = models.FloatField(default=0)  # 0-100
    
    # Performance metrics
    questions_attempted = models.IntegerField(default=0)
    correct_answers = models.IntegerField(default=0)
    study_time = models.IntegerField(default=0)  # Minutes
    
    # Last activity
    last_studied = models.DateTimeField(null=True, blank=True)
    last_assessment = models.DateTimeField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['user', 'topic']
        ordering = ['-mastery_score']

    def __str__(self):
        return f"{self.user.username} - {self.topic}: {self.get_mastery_level_display()}"

    def calculate_mastery(self):
        """Calculate mastery level based on performance."""
        if self.questions_attempted == 0:
            self.mastery_level = 0
            self.mastery_score = 0
            return
        
        accuracy = self.correct_answers / self.questions_attempted * 100
        
        # Factor in volume of practice
        volume_factor = min(1.0, self.questions_attempted / 50)
        
        # Factor in study time
        time_factor = min(1.0, self.study_time / 120)  # 2 hours of study = max
        
        # Calculate composite score
        self.mastery_score = (accuracy * 0.6 + volume_factor * 100 * 0.25 + time_factor * 100 * 0.15)
        
        # Determine level
        if self.mastery_score >= 90:
            self.mastery_level = 5
        elif self.mastery_score >= 75:
            self.mastery_level = 4
        elif self.mastery_score >= 60:
            self.mastery_level = 3
        elif self.mastery_score >= 40:
            self.mastery_level = 2
        elif self.mastery_score > 0:
            self.mastery_level = 1
        else:
            self.mastery_level = 0


class LearningStreak(models.Model):
    """Track learning streaks."""
    
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='streak_data')
    
    current_streak = models.IntegerField(default=0)
    longest_streak = models.IntegerField(default=0)
    
    last_activity_date = models.DateField(null=True, blank=True)
    streak_start_date = models.DateField(null=True, blank=True)
    
    # Streak freezes (if implementing premium features)
    freeze_available = models.IntegerField(default=0)
    freeze_used_date = models.DateField(null=True, blank=True)
    
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username} - {self.current_streak} day streak"


class Achievement(models.Model):
    """Achievement definitions."""
    
    ACHIEVEMENT_TYPES = [
        ('streak', 'Streak Achievement'),
        ('completion', 'Completion Achievement'),
        ('performance', 'Performance Achievement'),
        ('exploration', 'Exploration Achievement'),
        ('special', 'Special Achievement'),
    ]
    
    name = models.CharField(max_length=100)
    description = models.TextField()
    achievement_type = models.CharField(max_length=20, choices=ACHIEVEMENT_TYPES)
    
    icon = models.CharField(max_length=50, default='trophy')
    color = models.CharField(max_length=20, default='gold')
    
    # Requirements (JSON for flexibility)
    requirements = models.JSONField(default=dict)
    
    # Rewards
    xp_reward = models.IntegerField(default=0)
    
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class UserAchievement(models.Model):
    """Track user achievements."""
    
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='achievements')
    achievement = models.ForeignKey(Achievement, on_delete=models.CASCADE)
    
    earned_at = models.DateTimeField(auto_now_add=True)
    
    # Progress for progressive achievements
    progress = models.IntegerField(default=0)
    progress_max = models.IntegerField(default=100)

    class Meta:
        unique_together = ['user', 'achievement']
        ordering = ['-earned_at']

    def __str__(self):
        return f"{self.user.username} - {self.achievement.name}"
