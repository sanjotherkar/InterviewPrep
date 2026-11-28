from django.contrib.auth import logout
from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login as auth_login
from .models import QuizResult, MockInterviewAnswer,InterviewQuestion,QuizQuestion,UserProfile

def home(request):
    return render(request, 'home.html')


def register(request):
    error = ""

    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        email = request.POST.get("email", "").strip()
        password = request.POST.get("password", "")
        confirm_password = request.POST.get("confirm_password", "")

        if password != confirm_password:
            error = "Passwords do not match."

        elif User.objects.filter(username=username).exists():
            error = "Username already exists."

        elif User.objects.filter(email=email).exists():
            error = "Email already exists."

        else:
            User.objects.create_user(
                username=username,
                email=email,
                password=password
            )
            return redirect('login')

    return render(request, 'register.html', {'error': error})


def user_login(request):
    error = ""

    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            auth_login(request, user)
            return redirect('dashboard')
        else:
            error = "Invalid username or password."

    return render(request, 'login.html', {'error': error})

def dashboard(request):
    if not request.user.is_authenticated:
        return redirect('login')

    return render(request, 'dashboard.html')

def user_logout(request):
    logout(request)
    return redirect('home')    

def questions(request):
    if not request.user.is_authenticated:
        return redirect('login')

    selected_category = request.GET.get('category')

    categories = []

    for value, label in InterviewQuestion.CATEGORY_CHOICES:
        count = InterviewQuestion.objects.filter(
            category=value
        ).count()

        categories.append({
            'value': value,
            'label': label,
            'count': count
        })

    all_questions = InterviewQuestion.objects.none()

    if selected_category in dict(InterviewQuestion.CATEGORY_CHOICES):
        all_questions = InterviewQuestion.objects.filter(
            category=selected_category
        )

    return render(request, 'questions.html', {
        'categories': categories,
        'selected_category': selected_category,
        'all_questions': all_questions
    })

def mock_interview(request):
    if not request.user.is_authenticated:
        return redirect('login')

    categories = [
        {'value': 'HR', 'label': 'HR Interview'},
        {'value': 'Python', 'label': 'Python'},
        {'value': 'HTML & CSS', 'label': 'HTML & CSS'},
        {'value': 'DBMS & SQL', 'label': 'DBMS & SQL'},
        {'value': 'Mixed', 'label': 'Mixed Interview'}
    ]

    if request.method == "POST":

        action = request.POST.get('action')

        # Start Interview
        if action == 'start':

            category = request.POST.get('category')
            request.session['mock_category'] = category

            if category == 'Mixed':
                selected_questions = []

                for value, label in InterviewQuestion.CATEGORY_CHOICES:
                    category_questions = list(
                        InterviewQuestion.objects.filter(
                            category=value
                        ).order_by('?')[:5]
                    )
                    selected_questions.extend(category_questions)

            elif category in dict(InterviewQuestion.CATEGORY_CHOICES):
                selected_questions = list(
                    InterviewQuestion.objects.filter(
                        category=category
                    ).order_by('?')[:5]
                )
            else:
                selected_questions = []

            if not selected_questions:
                return render(request, 'mock_interview.html', {
                    'categories': categories,
                    'error': 'No questions available.'
                })

            request.session['mock_questions'] = [
                q.question for q in selected_questions
            ]

            request.session['mock_question_index'] = 0

            return render(request, 'mock_interview.html', {
                'started': True,
                'question': selected_questions[0].question,
                'question_number': 1,
                'total_questions': len(selected_questions),
                'category_name': category
            })

        # Save Answer and Next Question
        elif action == 'answer':

            questions = request.session.get('mock_questions', [])
            index = request.session.get('mock_question_index', 0)

            answer = request.POST.get('answer', '').strip()

            if not questions:
                return redirect('mock_interview')

            if not answer:
                return render(request, 'mock_interview.html', {
                    'started': True,
                    'question': questions[index],
                    'question_number': index + 1,
                    'total_questions': len(questions),
                    'category_name': request.session.get('mock_category', '')
                })

            MockInterviewAnswer.objects.create(
                user=request.user,
                question=questions[index],
                answer=answer
            )

            index += 1
            request.session['mock_question_index'] = index

            if index >= len(questions):
                request.session.pop('mock_questions', None)
                request.session.pop('mock_question_index', None)

                return render(request, 'mock_interview.html', {
                    'completed': True
                })

            return render(request, 'mock_interview.html', {
                'started': True,
                'question': questions[index],
                'question_number': index + 1,
                'total_questions': len(questions),
                'category_name': request.session.get('mock_category', ''),
                'saved': True
            })

    return render(request, 'mock_interview.html', {
        'categories': categories
    })

def quiz(request):
    if not request.user.is_authenticated:
        return redirect('login')

    categories = [
        {'value': 'HR', 'label': 'HR Interview'},
        {'value': 'Python', 'label': 'Python'},
        {'value': 'HTML & CSS', 'label': 'HTML & CSS'},
        {'value': 'DBMS & SQL', 'label': 'DBMS & SQL'}
    ]

    selected_category = request.GET.get('category') or request.POST.get('category')
    questions = []
    error = None

    if request.method == "POST":
        questions = list(
            QuizQuestion.objects.filter(
                category=selected_category
            ).order_by('id')[:10]
        )

        if len(questions) != 10:
            error = "This category does not have 10 questions yet."
        else:
            score = 0

            for question in questions:
                selected = request.POST.get(
                    f'question_{question.id}', ''
                ).upper()

                if selected == question.correct_answer.upper():
                    score += 1

            percentage = (score / 10) * 100

            QuizResult.objects.create(
                user=request.user,
                category=selected_category,
                score=score,
                total_questions=10,
                percentage=percentage
            )

            return render(request, 'quiz.html', {
                'categories': categories,
                'completed': True,
                'saved_score': score,
                'saved_percentage': round(percentage, 2),
                'selected_category': selected_category
            })

    elif selected_category:
        questions = list(
            QuizQuestion.objects.filter(
                category=selected_category
            ).order_by('id')[:10]
        )

        if len(questions) != 10:
            error = "This category does not have 10 questions yet."

    return render(request, 'quiz.html', {
        'categories': categories,
        'selected_category': selected_category,
        'questions': questions,
        'error': error
    })

def performance(request):
    if not request.user.is_authenticated:
        return redirect('login')

    results = QuizResult.objects.filter(
        user=request.user
    ).order_by('-attempted_at')

    answers = MockInterviewAnswer.objects.filter(
        user=request.user
    )

    saved_answers = answers.count()

    total_questions_attempted = saved_answers

    # Each mock interview has 5 questions
    total_mock_interviews = saved_answers // 10

    total_attempts = results.count()

    if total_attempts > 0:
        average_score = sum(
            item.percentage for item in results
        ) / total_attempts
    else:
        average_score = 0

    return render(request, 'performance.html', {
        'results': results,
        'total_attempts': total_attempts,
        'average_score': round(average_score, 2),
        'total_mock_interviews': total_mock_interviews,
        'total_questions_attempted': total_questions_attempted,
        'saved_answers': saved_answers
    })

def interview_tips(request):
    if not request.user.is_authenticated:
        return redirect('login')

    return render(request, 'interview_tips.html')    

def resume_preparation(request):
    if not request.user.is_authenticated:
        return redirect('login')
    return render(request, 'resume_preparation.html')    

def communication_skills(request):
    if not request.user.is_authenticated:
        return redirect('login')
    return render(request, 'communication_skills.html')   

def career_guidance(request):
    if not request.user.is_authenticated:
        return redirect('login')
    return render(request, 'career_guidance.html')  

from .models import UserProfile

def profile(request):
    if not request.user.is_authenticated:
        return redirect('login')

    user_profile, created = UserProfile.objects.get_or_create(
        user=request.user
    )

    error = ""

    if request.method == "POST":
        first_name = request.POST.get('first_name', '').strip()
        last_name = request.POST.get('last_name', '').strip()
        email = request.POST.get('email', '').strip()
        phone_number = request.POST.get('phone_number', '').strip()
        college_name = request.POST.get('college_name', '').strip()

        if User.objects.filter(email=email).exclude(
            id=request.user.id
        ).exists():
            error = "This email is already registered."

        else:
            request.user.first_name = first_name
            request.user.last_name = last_name
            request.user.email = email
            request.user.save()

            user_profile.phone_number = phone_number
            user_profile.college_name = college_name
            user_profile.save()

            return render(request, 'profile.html', {
    'user_profile': user_profile,
    'error': '',
    'success': 'Your profile has been updated successfully!'
})

    return render(request, 'profile.html', {
        'user_profile': user_profile,
        'error': error
    })       