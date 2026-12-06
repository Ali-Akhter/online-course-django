from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .models import Choice, Course, Enrollment, Submission

PASS_PERCENTAGE = 70


def extract_answers(request):
    """Return the selected choice ids from POST keys named question_<id>."""
    selected = []
    for key, value in request.POST.items():
        if key.startswith('question_'):
            try:
                selected.append(int(value))
            except (TypeError, ValueError):
                continue
    return selected


@login_required
def course_list(request):
    courses = Course.objects.all()
    return render(request, 'onlinecourse/course_list.html', {'courses': courses})


@login_required
def course_detail(request, course_id):
    course = get_object_or_404(Course, pk=course_id)
    last_submission = Submission.objects.filter(
        enrollment__user=request.user, enrollment__course=course
    ).first()
    context = {
        'course': course,
        'lessons': course.lessons.all(),
        'questions': course.questions.prefetch_related('choices'),
        'last_submission': last_submission,
    }
    return render(request, 'onlinecourse/course_details_bootstrap.html', context)


@login_required
@require_POST
def submit(request, course_id):
    course = get_object_or_404(Course, pk=course_id)

    if not course.questions.exists():
        messages.warning(request, 'This course has no exam questions yet.')
        return redirect('onlinecourse:course_detail', course_id=course.id)

    enrollment, _ = Enrollment.objects.get_or_create(user=request.user, course=course)
    selected_ids = extract_answers(request)

    submission = Submission.objects.create(enrollment=enrollment)
    submission.choices.set(
        Choice.objects.filter(pk__in=selected_ids, question__course=course)
    )
    return redirect(
        'onlinecourse:show_exam_result',
        course_id=course.id,
        submission_id=submission.id,
    )


@login_required
def show_exam_result(request, course_id, submission_id):
    course = get_object_or_404(Course, pk=course_id)
    submission = get_object_or_404(
        Submission,
        pk=submission_id,
        enrollment__user=request.user,
        enrollment__course=course,
    )
    selected_ids = set(submission.choices.values_list('id', flat=True))

    results = []
    score = 0
    total = 0
    for question in course.questions.prefetch_related('choices'):
        choices = list(question.choices.all())
        question_selected = [c.id for c in choices if c.id in selected_ids]
        is_correct = question.is_get_score(question_selected)

        total += question.grade
        if is_correct:
            score += question.grade

        results.append({
            'question': question,
            'choices': choices,
            'selected_ids': set(question_selected),
            'is_correct': is_correct,
        })

    percentage = round(score * 100 / total, 1) if total else 0

    context = {
        'course': course,
        'submission': submission,
        'results': results,
        'score': score,
        'total': total,
        'percentage': percentage,
        'passed': percentage >= PASS_PERCENTAGE,
        'pass_percentage': PASS_PERCENTAGE,
    }
    return render(request, 'onlinecourse/exam_result.html', context)