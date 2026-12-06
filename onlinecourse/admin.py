from django.contrib import admin
from django.contrib.admin import ModelAdmin, TabularInline

from .models import Course, Lesson, Question, Choice, Submission


class ChoiceInline(TabularInline):
    model = Choice
    extra = 4


class QuestionInline(TabularInline):
    model = Question
    extra = 1
    show_change_link = True


class CourseAdmin(ModelAdmin):
    list_display = ('title', 'created_at')
    search_fields = ('title',)
    inlines = [QuestionInline]


class QuestionAdmin(ModelAdmin):
    list_display = ('text', 'course', 'order')
    list_filter = ('course',)
    inlines = [ChoiceInline]


class LessonAdmin(ModelAdmin):
    list_display = ('title', 'course', 'order')
    list_filter = ('course',)
    search_fields = ('title',)


admin.site.register(Course, CourseAdmin)
admin.site.register(Question, QuestionAdmin)
admin.site.register(Lesson, LessonAdmin)
admin.site.register(Submission)