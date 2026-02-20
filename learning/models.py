"""
Models for the learning modules system.
"""
from django.db import models
from django.conf import settings


class Category(models.Model):
    """Category for organizing learning content."""
    
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=50, default='book')  # Icon class name
    color = models.CharField(max_length=20, default='emerald')  # Tailwind color
    order = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = 'Categories'
        ordering = ['order', 'name']

    def __str__(self):
        return self.name

    @property
    def module_count(self):
        return self.modules.filter(is_published=True).count()


class Module(models.Model):
    """Learning module containing lessons and content."""
    
    DIFFICULTY_LEVELS = [
        (1, 'Beginner'),
        (2, 'Intermediate'),
        (3, 'Advanced'),
        (4, 'Expert'),
    ]
    
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='modules')
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    description = models.TextField()
    thumbnail = models.ImageField(upload_to='modules/', null=True, blank=True)
    
    difficulty = models.IntegerField(choices=DIFFICULTY_LEVELS, default=2)
    estimated_duration = models.IntegerField(help_text="Duration in minutes")
    prerequisites = models.ManyToManyField('self', symmetrical=False, blank=True, related_name='required_for')
    
    is_published = models.BooleanField(default=False)
    is_featured = models.BooleanField(default=False)
    order = models.IntegerField(default=0)
    
    # Metadata
    learning_objectives = models.JSONField(default=list, blank=True)
    keywords = models.JSONField(default=list, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['category', 'order', 'title']

    def __str__(self):
        return self.title

    @property
    def lesson_count(self):
        return self.lessons.count()

    @property
    def difficulty_display(self):
        return dict(self.DIFFICULTY_LEVELS).get(self.difficulty, 'Unknown')


class Lesson(models.Model):
    """Individual lesson within a module."""
    
    CONTENT_TYPES = [
        ('text', 'Text Content'),
        ('video', 'Video'),
        ('interactive', 'Interactive'),
        ('lab_simulation', 'Lab Simulation'),
    ]
    
    module = models.ForeignKey(Module, on_delete=models.CASCADE, related_name='lessons')
    title = models.CharField(max_length=200)
    slug = models.SlugField()
    
    content_type = models.CharField(max_length=20, choices=CONTENT_TYPES, default='text')
    content = models.TextField()  # Main content (HTML/Markdown)
    content_ai_enhanced = models.TextField(blank=True)  # AI-generated enhanced content
    
    video_url = models.URLField(blank=True)
    attachments = models.JSONField(default=list, blank=True)
    
    order = models.IntegerField(default=0)
    estimated_duration = models.IntegerField(help_text="Duration in minutes", default=10)
    
    # AI Content Generation
    ai_generated = models.BooleanField(default=False)
    last_ai_update = models.DateTimeField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['module', 'order']
        unique_together = ['module', 'slug']

    def __str__(self):
        return f"{self.module.title} - {self.title}"


class UserModuleProgress(models.Model):
    """Track user progress through modules."""
    
    STATUS_CHOICES = [
        ('not_started', 'Not Started'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
    ]
    
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='module_progress')
    module = models.ForeignKey(Module, on_delete=models.CASCADE, related_name='user_progress')
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='not_started')
    progress_percentage = models.IntegerField(default=0)
    
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    last_accessed = models.DateTimeField(auto_now=True)
    
    time_spent = models.IntegerField(default=0, help_text="Time spent in minutes")
    
    # Bookmarking
    is_bookmarked = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['user', 'module']
        ordering = ['-last_accessed']

    def __str__(self):
        return f"{self.user.username} - {self.module.title}"


class UserLessonProgress(models.Model):
    """Track user progress through individual lessons."""
    
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='lesson_progress')
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name='user_progress')
    
    is_completed = models.BooleanField(default=False)
    completion_date = models.DateTimeField(null=True, blank=True)
    
    time_spent = models.IntegerField(default=0, help_text="Time spent in minutes")
    notes = models.TextField(blank=True)
    
    # Rating and feedback
    rating = models.IntegerField(null=True, blank=True)  # 1-5 stars
    feedback = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['user', 'lesson']

    def __str__(self):
        return f"{self.user.username} - {self.lesson.title}"


class LearningPath(models.Model):
    """Curated learning paths combining multiple modules."""
    
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    description = models.TextField()
    thumbnail = models.ImageField(upload_to='learning_paths/', null=True, blank=True)
    
    modules = models.ManyToManyField(Module, through='LearningPathModule')
    
    difficulty = models.IntegerField(choices=Module.DIFFICULTY_LEVELS, default=2)
    estimated_duration = models.IntegerField(help_text="Total duration in hours")
    
    is_published = models.BooleanField(default=False)
    is_featured = models.BooleanField(default=False)
    
    # AI-generated path
    ai_generated = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-is_featured', 'title']

    def __str__(self):
        return self.title


class LearningPathModule(models.Model):
    """Many-to-many relationship for learning path modules with ordering."""
    
    learning_path = models.ForeignKey(LearningPath, on_delete=models.CASCADE)
    module = models.ForeignKey(Module, on_delete=models.CASCADE)
    order = models.IntegerField(default=0)
    is_required = models.BooleanField(default=True)

    class Meta:
        ordering = ['order']
        unique_together = ['learning_path', 'module']


class UserLearningPathProgress(models.Model):
    """Track user progress through learning paths."""
    
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='path_progress')
    learning_path = models.ForeignKey(LearningPath, on_delete=models.CASCADE, related_name='user_progress')
    
    progress_percentage = models.IntegerField(default=0)
    is_completed = models.BooleanField(default=False)
    
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ['user', 'learning_path']

    def __str__(self):
        return f"{self.user.username} - {self.learning_path.title}"


class StudySession(models.Model):
    """Track individual study sessions."""
    
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='study_sessions')
    module = models.ForeignKey(Module, on_delete=models.SET_NULL, null=True, blank=True)
    lesson = models.ForeignKey(Lesson, on_delete=models.SET_NULL, null=True, blank=True)
    
    started_at = models.DateTimeField(auto_now_add=True)
    ended_at = models.DateTimeField(null=True, blank=True)
    duration = models.IntegerField(default=0, help_text="Duration in minutes")
    
    # Session data
    pages_viewed = models.IntegerField(default=0)
    interactions = models.IntegerField(default=0)

    class Meta:
        ordering = ['-started_at']

    def __str__(self):
        return f"{self.user.username} - {self.started_at}"
