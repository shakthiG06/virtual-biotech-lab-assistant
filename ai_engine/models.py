"""
Models for AI engine functionality.
"""
from django.db import models
from django.conf import settings


class ChatSession(models.Model):
    """AI tutor chat session."""
    
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='chat_sessions')
    
    title = models.CharField(max_length=200, default='New Chat')
    topic = models.CharField(max_length=100, blank=True)
    
    # Context from learning
    module = models.ForeignKey(
        'learning.Module',
        on_delete=models.SET_NULL,
        null=True, blank=True
    )
    lesson = models.ForeignKey(
        'learning.Lesson',
        on_delete=models.SET_NULL,
        null=True, blank=True
    )
    
    # System prompt customization
    system_prompt = models.TextField(blank=True)
    
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-updated_at']

    def __str__(self):
        return f"{self.user.username} - {self.title}"


class ChatMessage(models.Model):
    """Individual chat messages."""
    
    ROLE_CHOICES = [
        ('user', 'User'),
        ('assistant', 'Assistant'),
        ('system', 'System'),
    ]
    
    session = models.ForeignKey(ChatSession, on_delete=models.CASCADE, related_name='messages')
    
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)
    content = models.TextField()
    
    # For tracking AI response quality
    was_helpful = models.BooleanField(null=True, blank=True)
    
    # Token usage tracking
    tokens_used = models.IntegerField(default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"{self.session.title} - {self.role}: {self.content[:50]}"


class GeneratedContent(models.Model):
    """Track AI-generated content."""
    
    CONTENT_TYPES = [
        ('lesson', 'Lesson Content'),
        ('quiz', 'Quiz Questions'),
        ('explanation', 'Explanation'),
        ('summary', 'Summary'),
        ('learning_path', 'Learning Path'),
    ]
    
    content_type = models.CharField(max_length=20, choices=CONTENT_TYPES)
    prompt = models.TextField()
    generated_text = models.TextField()
    
    # Quality tracking
    rating = models.IntegerField(null=True, blank=True)
    feedback = models.TextField(blank=True)
    
    # Metadata
    model_used = models.CharField(max_length=50, default='gpt-4')
    tokens_used = models.IntegerField(default=0)
    generation_time = models.FloatField(default=0)
    
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True, blank=True
    )
    
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']


class LearningRecommendation(models.Model):
    """AI-generated learning recommendations."""
    
    RECOMMENDATION_TYPES = [
        ('module', 'Module Recommendation'),
        ('topic', 'Topic Suggestion'),
        ('review', 'Review Suggestion'),
        ('practice', 'Practice Recommendation'),
    ]
    
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='recommendations')
    
    recommendation_type = models.CharField(max_length=20, choices=RECOMMENDATION_TYPES)
    title = models.CharField(max_length=200)
    description = models.TextField()
    
    # Link to content
    module = models.ForeignKey(
        'learning.Module',
        on_delete=models.SET_NULL,
        null=True, blank=True
    )
    
    priority = models.IntegerField(default=5)  # 1-10
    
    is_dismissed = models.BooleanField(default=False)
    is_completed = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-priority', '-created_at']

    def __str__(self):
        return f"{self.user.username} - {self.title}"


class ConceptExplanation(models.Model):
    """AI-generated concept explanations at different levels."""
    
    term = models.CharField(max_length=200)
    topic = models.CharField(max_length=100)
    
    # Different explanation levels
    beginner_explanation = models.TextField(blank=True)
    intermediate_explanation = models.TextField(blank=True)
    advanced_explanation = models.TextField(blank=True)
    
    # Related concepts
    related_terms = models.JSONField(default=list, blank=True)
    
    # Examples
    examples = models.JSONField(default=list, blank=True)
    
    # Visualizations
    diagram_description = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['term', 'topic']
        ordering = ['term']

    def __str__(self):
        return self.term
