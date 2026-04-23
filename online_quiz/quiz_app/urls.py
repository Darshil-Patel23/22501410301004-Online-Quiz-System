from django.urls import path
from . import views

urlpatterns = [
    # Auth
    path('', views.home, name='home'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Admin
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('create-quiz/', views.create_quiz, name='create_quiz'),
    path('edit-quiz/<int:quiz_id>/', views.edit_quiz, name='edit_quiz'),
    path('delete-quiz/<int:quiz_id>/', views.delete_quiz, name='delete_quiz'),
    path('quiz/<int:quiz_id>/admin/', views.quiz_detail_admin, name='quiz_detail_admin'),
    path('quiz/<int:quiz_id>/add-question/', views.add_question, name='add_question'),
    path('question/<int:question_id>/edit/', views.edit_question, name='edit_question'),
    path('question/<int:question_id>/delete/', views.delete_question, name='delete_question'),
    path('manage-users/', views.manage_users, name='manage_users'),

    # Student
    path('dashboard/', views.student_dashboard, name='student_dashboard'),
    path('quizzes/', views.quiz_list, name='quiz_list'),
    path('attempt/<int:quiz_id>/', views.attempt_quiz, name='attempt_quiz'),
    path('result/<int:quiz_id>/', views.result_view, name='result'),
    path('leaderboard/<int:quiz_id>/', views.leaderboard, name='leaderboard'),
    path('my-results/', views.my_results, name='my_results'),
]
