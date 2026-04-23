from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class Profile(models.Model):
    ROLE_CHOICES = [('admin', 'Admin/Teacher'), ('student', 'Student')]
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='student')
    avatar_color = models.CharField(max_length=7, default='#6C63FF')

    def __str__(self):
        return f"{self.user.username} ({self.role})"

    def is_admin(self):
        return self.role == 'admin'

    def is_student(self):
        return self.role == 'student'


class Quiz(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='quizzes')
    total_marks = models.PositiveIntegerField(default=10)
    time_limit = models.PositiveIntegerField(help_text='Time limit in minutes', default=10)
    is_published = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    negative_marking = models.BooleanField(default=False)
    negative_marks = models.FloatField(default=0.25)
    shuffle_questions = models.BooleanField(default=False)
    category = models.CharField(max_length=100, blank=True, default='General')
    pass_percentage = models.PositiveIntegerField(default=40)

    def __str__(self):
        return self.title

    def question_count(self):
        return self.questions.count()

    def marks_per_question(self):
        count = self.question_count()
        return round(self.total_marks / count, 2) if count > 0 else 0

    def attempt_count(self):
        return self.results.count()

    def avg_score(self):
        results = self.results.all()
        if not results:
            return 0
        return round(sum(r.score for r in results) / len(results), 1)


class Question(models.Model):
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='questions')
    question_text = models.TextField()
    option1 = models.CharField(max_length=300)
    option2 = models.CharField(max_length=300)
    option3 = models.CharField(max_length=300)
    option4 = models.CharField(max_length=300)
    OPTION_CHOICES = [('1', 'Option 1'), ('2', 'Option 2'), ('3', 'Option 3'), ('4', 'Option 4')]
    correct_option = models.CharField(max_length=1, choices=OPTION_CHOICES)
    explanation = models.TextField(blank=True, help_text='Explanation for the correct answer')
    marks = models.FloatField(default=1.0)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return f"Q{self.order}: {self.question_text[:60]}"

    def get_correct_option_text(self):
        options = {
            '1': self.option1,
            '2': self.option2,
            '3': self.option3,
            '4': self.option4,
        }
        return options.get(self.correct_option, '')


class Result(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='results')
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='results')
    score = models.FloatField(default=0)
    total_marks = models.FloatField(default=0)
    correct_answers = models.PositiveIntegerField(default=0)
    wrong_answers = models.PositiveIntegerField(default=0)
    unattempted = models.PositiveIntegerField(default=0)
    date_attempted = models.DateTimeField(default=timezone.now)
    time_taken = models.PositiveIntegerField(default=0, help_text='Time taken in seconds')
    percentage = models.FloatField(default=0)
    passed = models.BooleanField(default=False)

    class Meta:
        ordering = ['-date_attempted']
        unique_together = ['student', 'quiz']

    def __str__(self):
        return f"{self.student.username} - {self.quiz.title} - {self.score}/{self.total_marks}"

    def get_grade(self):
        p = self.percentage
        if p >= 90: return 'A+'
        if p >= 80: return 'A'
        if p >= 70: return 'B+'
        if p >= 60: return 'B'
        if p >= 50: return 'C'
        if p >= 40: return 'D'
        return 'F'

    def get_rank(self):
        better = Result.objects.filter(
            quiz=self.quiz, score__gt=self.score
        ).count()
        return better + 1


class Answer(models.Model):
    result = models.ForeignKey(Result, on_delete=models.CASCADE, related_name='answers')
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='answers')
    selected_option = models.CharField(max_length=1, blank=True, null=True)
    is_correct = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.result.student.username} - Q{self.question.id} - {'✓' if self.is_correct else '✗'}"
