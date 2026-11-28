from django.db import models
from django.contrib.auth.models import User


class QuizResult(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    category = models.CharField(max_length=50, default='Python')
    score = models.IntegerField()
    total_questions = models.IntegerField(default=5)
    percentage = models.FloatField()
    attempted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.score}/{self.total_questions}"

class MockInterviewAnswer(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    question = models.TextField()
    answer = models.TextField()
    attempted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - Mock Interview"        

class InterviewQuestion(models.Model):

    CATEGORY_CHOICES = [
        ('HR', 'HR Interview'),
        ('Python', 'Python'),
        ('HTML & CSS', 'HTML & CSS'),
        ('DBMS & SQL', 'DBMS & SQL'),
    ]

    category = models.CharField(
        max_length=50,
        choices=CATEGORY_CHOICES
    )

    question = models.TextField()
    answer = models.TextField(blank=True)

    def __str__(self):
        return self.category + " - " + self.question

class QuizQuestion(models.Model):
    CATEGORY_CHOICES = [
        ('HR', 'HR Interview'),
        ('Python', 'Python'),
        ('HTML & CSS', 'HTML & CSS'),
        ('DBMS & SQL', 'DBMS & SQL'),
    ]

    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)
    question = models.TextField()
    option_a = models.CharField(max_length=255)
    option_b = models.CharField(max_length=255)
    option_c = models.CharField(max_length=255)
    option_d = models.CharField(max_length=255)
    correct_answer = models.CharField(max_length=1)

    def __str__(self):
        return self.category + " - " + self.question  

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone_number = models.CharField(max_length=15, blank=True)
    college_name = models.CharField(max_length=150, blank=True)

    def __str__(self):
        return self.user.username + " - Profile"              

