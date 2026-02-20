"""
Models for quizzes and assessments.
"""
from django.db import models
from django.conf import settings
from django.utils.text import slugify


class Quiz(models.Model):
    """Quiz model for assessments."""
    
    QUIZ_TYPES = [
        ('lesson', 'Lesson Quiz'),
        ('module', 'Module Assessment'),
        ('practice', 'Practice Quiz'),
        ('diagnostic', 'Diagnostic Test'),
    ]
    
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    quiz_type = models.CharField(max_length=20, choices=QUIZ_TYPES, default='practice')
    
    # Relationship to learning content
    module = models.ForeignKey(
        'learning.Module', 
        on_delete=models.CASCADE, 
        null=True, blank=True,
        related_name='quizzes'
    )
    lesson = models.ForeignKey(
        'learning.Lesson', 
        on_delete=models.CASCADE, 
        null=True, blank=True,
        related_name='quizzes'
    )
    
    # Quiz settings
    time_limit = models.IntegerField(null=True, blank=True, help_text="Time limit in minutes")
    passing_score = models.IntegerField(default=70, help_text="Passing score percentage")
    max_attempts = models.IntegerField(default=3)
    shuffle_questions = models.BooleanField(default=True)
    show_answers = models.BooleanField(default=True, help_text="Show correct answers after completion")
    
    # Adaptive settings
    is_adaptive = models.BooleanField(default=False)
    difficulty_adjustment = models.BooleanField(default=False)
    
    # AI generation
    ai_generated = models.BooleanField(default=False)
    generation_prompt = models.TextField(blank=True)
    
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = 'Quizzes'
        ordering = ['-created_at']

    def __str__(self):
        return self.title
    
    @property
    def slug(self):
        """Generate a slug from the title."""
        return slugify(self.title)

    @property
    def question_count(self):
        return self.questions.count()


class Question(models.Model):
    """Question model for quizzes."""
    
    QUESTION_TYPES = [
        ('multiple_choice', 'Multiple Choice'),
        ('true_false', 'True/False'),
        ('short_answer', 'Short Answer'),
        ('fill_blank', 'Fill in the Blank'),
        ('matching', 'Matching'),
        ('ordering', 'Ordering/Sequencing'),
    ]
    
    DIFFICULTY_LEVELS = [
        (1, 'Easy'),
        (2, 'Medium'),
        (3, 'Hard'),
        (4, 'Expert'),
    ]
    
    BLOOM_LEVELS = [
        ('remember', 'Remember'),
        ('understand', 'Understand'),
        ('apply', 'Apply'),
        ('analyze', 'Analyze'),
        ('evaluate', 'Evaluate'),
        ('create', 'Create'),
    ]
    
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='questions')
    
    question_type = models.CharField(max_length=20, choices=QUESTION_TYPES, default='multiple_choice')
    question_text = models.TextField()
    explanation = models.TextField(blank=True, help_text="Explanation shown after answering")
    
    difficulty = models.IntegerField(choices=DIFFICULTY_LEVELS, default=2)
    bloom_level = models.CharField(max_length=20, choices=BLOOM_LEVELS, default='understand')
    
    points = models.IntegerField(default=1)
    order = models.IntegerField(default=0)
    
    # For adaptive learning
    topic_tags = models.JSONField(default=list, blank=True)
    
    # AI generation tracking
    ai_generated = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['quiz', 'order']

    def __str__(self):
        return f"{self.quiz.title} - Q{self.order + 1}"


class Answer(models.Model):
    """Answer choices for questions."""
    
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='answers')
    
    answer_text = models.TextField()
    is_correct = models.BooleanField(default=False)
    order = models.IntegerField(default=0)
    
    # For matching questions
    match_text = models.CharField(max_length=200, blank=True)
    
    # Feedback for this specific answer
    feedback = models.TextField(blank=True)

    class Meta:
        ordering = ['question', 'order']

    def __str__(self):
        return f"{self.question} - {self.answer_text[:50]}"


class QuizAttempt(models.Model):
    """Track user quiz attempts."""
    
    STATUS_CHOICES = [
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('timed_out', 'Timed Out'),
        ('abandoned', 'Abandoned'),
    ]
    
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='quiz_attempts')
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='attempts')
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='in_progress')
    
    score = models.FloatField(null=True, blank=True)
    max_score = models.FloatField(null=True, blank=True)
    percentage = models.FloatField(null=True, blank=True)
    passed = models.BooleanField(null=True, blank=True)
    
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    time_taken = models.IntegerField(null=True, blank=True, help_text="Time taken in seconds")
    
    # Question order for this attempt (for shuffled quizzes)
    question_order = models.JSONField(default=list, blank=True)
    
    # Adaptive quiz data
    current_difficulty = models.IntegerField(default=2)
    
    attempt_number = models.IntegerField(default=1)

    class Meta:
        ordering = ['-started_at']

    def __str__(self):
        return f"{self.user.username} - {self.quiz.title} (Attempt {self.attempt_number})"


class QuestionResponse(models.Model):
    """Track individual question responses."""
    
    attempt = models.ForeignKey(QuizAttempt, on_delete=models.CASCADE, related_name='responses')
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    
    selected_answers = models.ManyToManyField(Answer, blank=True)
    text_response = models.TextField(blank=True)  # For short answer questions
    
    is_correct = models.BooleanField(null=True, blank=True)
    points_earned = models.FloatField(default=0)
    
    # Time tracking
    time_spent = models.IntegerField(default=0, help_text="Time spent in seconds")
    
    # AI evaluation for short answers
    ai_feedback = models.TextField(blank=True)
    ai_score = models.FloatField(null=True, blank=True)
    
    answered_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['attempt', 'question']

    def __str__(self):
        return f"{self.attempt} - {self.question}"


class QuestionBank(models.Model):
    """Collection of questions for specific topics."""
    
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    topic = models.CharField(max_length=100)
    
    category = models.ForeignKey(
        'learning.Category', 
        on_delete=models.SET_NULL, 
        null=True, blank=True
    )
    
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class BankQuestion(models.Model):
    """Questions in the question bank."""
    
    bank = models.ForeignKey(QuestionBank, on_delete=models.CASCADE, related_name='questions')
    
    question_type = models.CharField(
        max_length=20, 
        choices=Question.QUESTION_TYPES, 
        default='multiple_choice'
    )
    question_text = models.TextField()
    explanation = models.TextField(blank=True)
    
    difficulty = models.IntegerField(choices=Question.DIFFICULTY_LEVELS, default=2)
    bloom_level = models.CharField(
        max_length=20, 
        choices=Question.BLOOM_LEVELS, 
        default='understand'
    )
    
    answers = models.JSONField(default=list)  # List of answer objects
    
    topic_tags = models.JSONField(default=list, blank=True)
    
    usage_count = models.IntegerField(default=0)
    avg_correct_rate = models.FloatField(default=0)
    
    ai_generated = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.bank.name} - {self.question_text[:50]}"
