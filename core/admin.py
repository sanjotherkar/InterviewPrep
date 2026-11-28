from django.contrib import admin
from .models import QuizResult, MockInterviewAnswer, InterviewQuestion,QuizQuestion,UserProfile

admin.site.register(QuizResult)
admin.site.register(MockInterviewAnswer)
admin.site.register(InterviewQuestion)
admin.site.register(QuizQuestion)
admin.site.register(UserProfile)