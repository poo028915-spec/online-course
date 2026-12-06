from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from .models import Course, Enrollment, Question, Choice, Submission

def course_details(request, course_id):
    course = get_object_or_404(Course, pk=course_id)
    return render(request, 'onlinecourse/course_details_bootstrap.html', {'course': course})

@login_required
@require_POST
def submit(request, course_id):
    course = get_object_or_404(Course, pk=course_id)
    enrollment, _ = Enrollment.objects.get_or_create(user=request.user, course=course)
    submission = Submission.objects.create(enrollment=enrollment)
    ids = [v for v in request.POST.getlist('choices') if v.isdecimal()]
    submission.choices.set(Choice.objects.filter(pk__in=ids, question__course=course))
    return redirect('onlinecourse:show_exam_result', course_id=course.id, submission_id=submission.id)

@login_required
def show_exam_result(request, course_id, submission_id):
    course = get_object_or_404(Course, pk=course_id)
    submission = get_object_or_404(Submission, pk=submission_id, enrollment__user=request.user, enrollment__course=course)
    selected_ids = list(submission.choices.values_list('id', flat=True))
    questions = Question.objects.filter(course=course)
    total = score = 0
    results = []
    for question in questions:
        passed = question.is_get_score(selected_ids)
        total += question.grade
        score += question.grade if passed else 0
        results.append({'question': question, 'correct': passed})
    grade = 100 * score / total if total else 0
    context = {'course': course, 'selected_ids': selected_ids, 'grade': grade, 'score': score, 'total': total, 'percent': grade, 'passed': grade >= 70, 'results': results}
    return render(request, 'onlinecourse/exam_result_bootstrap.html', context)
