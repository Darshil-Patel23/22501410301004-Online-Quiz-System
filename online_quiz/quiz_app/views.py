from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Avg, Count, Q
from django.utils import timezone
import random

from .models import Profile, Quiz, Question, Result, Answer
from .forms import RegistrationForm, LoginForm, QuizForm, QuestionForm


def home(request):
    if request.user.is_authenticated:
        try:
            profile = request.user.profile
            if profile.is_admin():
                return redirect('admin_dashboard')
            else:
                return redirect('student_dashboard')
        except Profile.DoesNotExist:
            return redirect('student_dashboard')
    return redirect('login')


def register_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome {user.first_name}! Your account has been created.')
            return redirect('home')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = RegistrationForm()
    return render(request, 'quiz_app/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Welcome back, {user.first_name or user.username}!')
            return redirect('home')
        else:
            messages.error(request, 'Invalid username or password.')
    else:
        form = LoginForm()
    return render(request, 'quiz_app/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('login')


# ─── ADMIN VIEWS ─────────────────────────────────────────────────────────────

def admin_required(view_func):
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        try:
            if not request.user.profile.is_admin():
                messages.error(request, 'Access denied. Admin privileges required.')
                return redirect('student_dashboard')
        except Profile.DoesNotExist:
            messages.error(request, 'Profile not found.')
            return redirect('login')
        return view_func(request, *args, **kwargs)
    wrapper.__name__ = view_func.__name__
    return wrapper


@admin_required
def admin_dashboard(request):
    quizzes = Quiz.objects.filter(created_by=request.user).annotate(
        q_count=Count('questions'),
        attempt_count=Count('results')
    ).order_by('-created_at')
    total_students = Profile.objects.filter(role='student').count()
    total_results = Result.objects.filter(quiz__created_by=request.user).count()
    recent_results = Result.objects.filter(
        quiz__created_by=request.user
    ).select_related('student', 'quiz').order_by('-date_attempted')[:8]
    context = {
        'quizzes': quizzes,
        'total_quizzes': quizzes.count(),
        'total_students': total_students,
        'total_results': total_results,
        'recent_results': recent_results,
    }
    return render(request, 'quiz_app/admin_dashboard.html', context)


@admin_required
def create_quiz(request):
    if request.method == 'POST':
        form = QuizForm(request.POST)
        if form.is_valid():
            quiz = form.save(commit=False)
            quiz.created_by = request.user
            quiz.save()
            messages.success(request, f'Quiz "{quiz.title}" created! Now add questions.')
            return redirect('add_question', quiz_id=quiz.id)
        else:
            messages.error(request, 'Please fix the errors.')
    else:
        form = QuizForm()
    return render(request, 'quiz_app/create_quiz.html', {'form': form, 'title': 'Create Quiz'})


@admin_required
def edit_quiz(request, quiz_id):
    quiz = get_object_or_404(Quiz, id=quiz_id, created_by=request.user)
    if request.method == 'POST':
        form = QuizForm(request.POST, instance=quiz)
        if form.is_valid():
            form.save()
            messages.success(request, f'Quiz "{quiz.title}" updated!')
            return redirect('quiz_detail_admin', quiz_id=quiz.id)
        else:
            messages.error(request, 'Please fix the errors.')
    else:
        form = QuizForm(instance=quiz)
    return render(request, 'quiz_app/create_quiz.html', {'form': form, 'quiz': quiz, 'title': 'Edit Quiz'})


@admin_required
def delete_quiz(request, quiz_id):
    quiz = get_object_or_404(Quiz, id=quiz_id, created_by=request.user)
    if request.method == 'POST':
        title = quiz.title
        quiz.delete()
        messages.success(request, f'Quiz "{title}" deleted.')
        return redirect('admin_dashboard')
    return render(request, 'quiz_app/confirm_delete.html', {'object': quiz, 'type': 'Quiz'})


@admin_required
def quiz_detail_admin(request, quiz_id):
    quiz = get_object_or_404(Quiz, id=quiz_id, created_by=request.user)
    questions = quiz.questions.all()
    results = Result.objects.filter(quiz=quiz).select_related('student').order_by('-score')
    avg_score = results.aggregate(avg=Avg('score'))['avg'] or 0
    pass_count = results.filter(passed=True).count()
    context = {
        'quiz': quiz,
        'questions': questions,
        'results': results,
        'avg_score': round(avg_score, 1),
        'pass_count': pass_count,
        'fail_count': results.count() - pass_count,
    }
    return render(request, 'quiz_app/quiz_detail_admin.html', context)


@admin_required
def add_question(request, quiz_id):
    quiz = get_object_or_404(Quiz, id=quiz_id, created_by=request.user)
    if request.method == 'POST':
        form = QuestionForm(request.POST)
        if form.is_valid():
            question = form.save(commit=False)
            question.quiz = quiz
            if not question.order:
                question.order = quiz.questions.count() + 1
            question.save()
            messages.success(request, 'Question added!')
            if 'add_another' in request.POST:
                return redirect('add_question', quiz_id=quiz.id)
            return redirect('quiz_detail_admin', quiz_id=quiz.id)
        else:
            messages.error(request, 'Please fix the errors.')
    else:
        form = QuestionForm(initial={'order': quiz.questions.count() + 1, 'marks': quiz.marks_per_question()})
    context = {'form': form, 'quiz': quiz, 'questions': quiz.questions.all()}
    return render(request, 'quiz_app/add_question.html', context)


@admin_required
def edit_question(request, question_id):
    question = get_object_or_404(Question, id=question_id, quiz__created_by=request.user)
    if request.method == 'POST':
        form = QuestionForm(request.POST, instance=question)
        if form.is_valid():
            form.save()
            messages.success(request, 'Question updated!')
            return redirect('quiz_detail_admin', quiz_id=question.quiz.id)
    else:
        form = QuestionForm(instance=question)
    return render(request, 'quiz_app/add_question.html', {
        'form': form, 'quiz': question.quiz, 'question': question,
        'questions': question.quiz.questions.all()
    })


@admin_required
def delete_question(request, question_id):
    question = get_object_or_404(Question, id=question_id, quiz__created_by=request.user)
    quiz_id = question.quiz.id
    question.delete()
    messages.success(request, 'Question deleted.')
    return redirect('quiz_detail_admin', quiz_id=quiz_id)


@admin_required
def manage_users(request):
    students = Profile.objects.filter(role='student').select_related('user')
    admins = Profile.objects.filter(role='admin').select_related('user')
    return render(request, 'quiz_app/manage_users.html', {
        'students': students, 'admins': admins
    })


# ─── STUDENT VIEWS ────────────────────────────────────────────────────────────

def student_required(view_func):
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        return view_func(request, *args, **kwargs)
    wrapper.__name__ = view_func.__name__
    return wrapper


@student_required
def student_dashboard(request):
    attempted_quiz_ids = Result.objects.filter(
        student=request.user
    ).values_list('quiz_id', flat=True)
    available_quizzes = Quiz.objects.filter(is_published=True).exclude(
        id__in=attempted_quiz_ids
    ).annotate(q_count=Count('questions')).order_by('-created_at')
    my_results = Result.objects.filter(
        student=request.user
    ).select_related('quiz').order_by('-date_attempted')
    avg_score_pct = my_results.aggregate(avg=Avg('percentage'))['avg'] or 0
    context = {
        'available_quizzes': available_quizzes,
        'my_results': my_results,
        'total_attempted': my_results.count(),
        'passed': my_results.filter(passed=True).count(),
        'avg_score': round(avg_score_pct, 1),
    }
    return render(request, 'quiz_app/student_dashboard.html', context)


@student_required
def quiz_list(request):
    attempted_ids = Result.objects.filter(student=request.user).values_list('quiz_id', flat=True)
    quizzes = Quiz.objects.filter(is_published=True).annotate(
        q_count=Count('questions')
    ).order_by('-created_at')
    category = request.GET.get('category', '')
    search = request.GET.get('search', '')
    if category:
        quizzes = quizzes.filter(category__icontains=category)
    if search:
        quizzes = quizzes.filter(Q(title__icontains=search) | Q(description__icontains=search))
    categories = Quiz.objects.filter(is_published=True).values_list('category', flat=True).distinct()
    context = {
        'quizzes': quizzes,
        'attempted_ids': list(attempted_ids),
        'categories': categories,
        'selected_category': category,
        'search': search,
    }
    return render(request, 'quiz_app/quiz_list.html', context)


@student_required
def attempt_quiz(request, quiz_id):
    quiz = get_object_or_404(Quiz, id=quiz_id, is_published=True)
    # Check if already attempted
    if Result.objects.filter(student=request.user, quiz=quiz).exists():
        messages.warning(request, 'You have already attempted this quiz.')
        return redirect('result', quiz_id=quiz_id)

    questions = list(quiz.questions.all())
    if quiz.shuffle_questions:
        random.shuffle(questions)

    if request.method == 'POST':
        start_time = int(request.POST.get('start_time', 0))
        time_taken = int(timezone.now().timestamp()) - start_time if start_time else 0

        score = 0.0
        correct = 0
        wrong = 0
        unattempted = 0

        result = Result.objects.create(
            student=request.user,
            quiz=quiz,
            total_marks=quiz.total_marks,
            time_taken=time_taken,
        )

        for question in questions:
            selected = request.POST.get(f'question_{question.id}', '')
            is_correct = selected == question.correct_option
            if not selected:
                unattempted += 1
            elif is_correct:
                correct += 1
                score += question.marks
            else:
                wrong += 1
                if quiz.negative_marking:
                    score -= quiz.negative_marks
            Answer.objects.create(
                result=result,
                question=question,
                selected_option=selected if selected else None,
                is_correct=is_correct and bool(selected),
            )

        score = max(0, score)
        percentage = round((score / quiz.total_marks) * 100, 1) if quiz.total_marks > 0 else 0
        passed = percentage >= quiz.pass_percentage

        result.score = score
        result.correct_answers = correct
        result.wrong_answers = wrong
        result.unattempted = unattempted
        result.percentage = percentage
        result.passed = passed
        result.save()

        messages.success(request, 'Quiz submitted successfully!')
        return redirect('result', quiz_id=quiz.id)

    context = {
        'quiz': quiz,
        'questions': questions,
        'time_limit_seconds': quiz.time_limit * 60,
    }
    return render(request, 'quiz_app/attempt_quiz.html', context)


@student_required
def result_view(request, quiz_id):
    quiz = get_object_or_404(Quiz, id=quiz_id)
    result = get_object_or_404(Result, student=request.user, quiz=quiz)
    answers = result.answers.select_related('question').all()
    rank = result.get_rank()
    total_attempts = quiz.results.count()
    context = {
        'quiz': quiz,
        'result': result,
        'answers': answers,
        'rank': rank,
        'total_attempts': total_attempts,
        'grade': result.get_grade(),
    }
    return render(request, 'quiz_app/result.html', context)


@student_required
def leaderboard(request, quiz_id):
    quiz = get_object_or_404(Quiz, id=quiz_id)
    results = Result.objects.filter(quiz=quiz).select_related('student').order_by('-score', 'time_taken')
    my_result = Result.objects.filter(student=request.user, quiz=quiz).first()
    return render(request, 'quiz_app/leaderboard.html', {
        'quiz': quiz, 'results': results, 'my_result': my_result
    })


@student_required
def my_results(request):
    results = Result.objects.filter(student=request.user).select_related('quiz').order_by('-date_attempted')
    return render(request, 'quiz_app/my_results.html', {'results': results})
