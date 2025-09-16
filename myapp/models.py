from django.db import models
from django.contrib.auth import get_user_model
User = get_user_model()




class course_name(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    course_type = models.CharField(max_length=100)
    estimated_time = models.CharField(max_length=50)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    # ✅ Add this:
    image = models.ImageField(upload_to='course_images/', null=True, blank=True)

    def __str__(self):
        return self.title





from django.db import models
from django.contrib.auth.models import User

class LearningUnit(models.Model):
    title = models.CharField(max_length=255)
    course_name = models.CharField(max_length=255)  # ✅ NEW FIELD
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)

    def __str__(self):
        return f"{self.course_name} - {self.title}"  # Helpful for identifying by course

class LearningStep(models.Model):
    STEP_TYPES = [
        ('EXPLANATION', 'Explanation'),
        ('MCQ', 'Multiple Choice'),
        ('SHORT_ANSWER', 'Short Answer'),
        ('TRUE_FALSE', 'True/False'),
        ('FILL_BLANK', 'Fill in the Blank'),
    ]
    unit = models.ForeignKey(LearningUnit, related_name='steps', on_delete=models.CASCADE)
    step_type = models.CharField(max_length=20, choices=STEP_TYPES)
    content = models.TextField()  # question or explanation
    options = models.JSONField(blank=True, null=True)  # for MCQ or True/False
    correct_answer = models.CharField(max_length=255, blank=True, null=True)
    hint = models.TextField(blank=True, null=True)
    order = models.PositiveIntegerField()

    def __str__(self):
        return f"{self.step_type} - {self.content[:30]}"

class StudentAnswer(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE)
    step = models.ForeignKey(LearningStep, on_delete=models.CASCADE)
    answer = models.TextField()
    is_correct = models.BooleanField()
    timestamp = models.DateTimeField(auto_now_add=True)


class CourseModule(models.Model):
    course = models.ForeignKey(course_name, on_delete=models.CASCADE, related_name='modules')
    title = models.CharField(max_length=200)
    theory_content = models.TextField()
    learning_unit = models.ForeignKey('LearningUnit', null=True, blank=True, on_delete=models.SET_NULL)  # 🔗 Connects to interactive system
    order = models.PositiveIntegerField(default=0)

    def __str__(self):
        return self.title


class QuizQuestion(models.Model):
    module = models.ForeignKey(CourseModule, on_delete=models.CASCADE, related_name='questions')
    question_text = models.CharField(max_length=300)
    option_a = models.CharField(max_length=100)
    option_b = models.CharField(max_length=100)
    option_c = models.CharField(max_length=100)
    correct_option = models.CharField(max_length=1, choices=[('A', 'A'), ('B', 'B'), ('C', 'C')])

    def __str__(self):
        return self.question_text


class Feedback(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=200, default="Untitled Feedback")
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} - {self.student.username}"