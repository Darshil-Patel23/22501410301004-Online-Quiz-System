from django.contrib import admin
from .models import Profile, Quiz, Question, Result, Answer


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'role']
    list_filter = ['role']


class QuestionInline(admin.TabularInline):
    model = Question
    extra = 1


@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    list_display = ['title', 'created_by', 'is_published', 'time_limit', 'total_marks', 'created_at']
    list_filter = ['is_published', 'category']
    search_fields = ['title', 'description']
    inlines = [QuestionInline]


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ['question_text', 'quiz', 'correct_option', 'marks']
    list_filter = ['quiz']


class AnswerInline(admin.TabularInline):
    model = Answer
    extra = 0
    readonly_fields = ['question', 'selected_option', 'is_correct']


@admin.register(Result)
class ResultAdmin(admin.ModelAdmin):
    list_display = ['student', 'quiz', 'score', 'percentage', 'passed', 'date_attempted']
    list_filter = ['passed', 'quiz']
    inlines = [AnswerInline]
