from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('logout/', views.user_logout, name='logout'),
    path('questions/', views.questions, name='questions'),
    path('mock-interview/', views.mock_interview, name='mock_interview'),
    path('quiz/', views.quiz, name='quiz'),
    path('performance/', views.performance, name='performance'),
    path('interview-tips/', views.interview_tips, name='interview_tips'),
    path('resume-preparation/', views.resume_preparation, name='resume_preparation'),
    path('communication-skills/', views.communication_skills, name='communication_skills'),
    path('career-guidance/', views.career_guidance, name='career_guidance'),
    path('profile/', views.profile, name='profile'),
]