from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .models import PASS_PERCENTAGE, Choice, Course, Submission


@login_required
def course_list(request):
    courses = Course.objects.all()
    return render(request, 'onlinecourse/course_list.html', {'courses': courses})


@login_required
def course_detail(request, course_id):
    course = get_object_or_404(Course, pk=course_id)
    context = {
        'course': course,
        'lessons': course.lessons.all(),
        'questions': course.questions.prefetch_related('choices'),
        'last_submission': Submission.objects.filter(
            user=request.user, course=course
        ).first(),
    }
    return render(request, 'onlinecourse/course_details_bootstrap.html', context)


@login_required
@require_POST
def submit(request, course_id):
    course = get_object_or_404(Course, pk=course_id)
    questions = list(course.questions.all())

    if not questions:
        messages.warning(request, 'This course has no exam questions yet.')
        return redirect('onlinecourse:course_detail', course_id=course.id)

    # Map each question id to the set of its correct choice ids
    correct_choices = {}
    for choice in Choice.objects.filter(question__course=course, is_correct=True):
        correct_choices.setdefault(choice.question_id, set()).add(choice.id)

    score = 0
    for question in questions:
        raw_answer = request.POST.get(f'question_{question.id}')
        try:
            selected_id = int(raw_answer)
        except (TypeError, ValueError):
            continue  # unanswered or invalid answer counts as wrong
        if selected_id in correct_choices.get(question.id, set()):
            score += 1

    submission = Submission.objects.create(
        user=request.user,
        course=course,
        score=score,
        total=len(questions),
    )
    return redirect('onlinecourse:show_exam_result', submission_id=submission.id)


@login_required
def show_exam_result(request, submission_id):
    submission = get_object_or_404(
        Submission.objects.select_related('course'),
        pk=submission_id,
        user=request.user,
    )
    context = {
        'submission': submission,
        'pass_percentage': PASS_PERCENTAGE,
    }
    return render(request, 'onlinecourse/exam_result.html', context)