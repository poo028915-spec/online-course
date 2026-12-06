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
    submission.choices.set(Choice.objects.filter(pk__in=ids, question__lesson__course=course))
    return redirect('onlinecourse:show_exam_result', course_id=course.id, submission_id=submission.id)

@login_required
def show_exam_result(request, course_id, submission_id):
    submission = get_object_or_404(Submission, pk=submission_id, enrollment__user=request.user, enrollment__course_id=course_id)
    questions = Question.objects.filter(lesson__course_id=course_id)
    total = score = 0
    results = []
    for question in questions:
        selected = set(submission.choices.filter(question=question).values_list('pk', flat=True))
        correct = set(question.choice_set.filter(is_correct=True).values_list('pk', flat=True))
        passed = bool(correct) and selected == correct
        total += question.grade
        score += question.grade if passed else 0
        results.append({'question': question, 'correct': passed})
    percent = 100 * score / total if total else 0
    return render(request, 'onlinecourse/exam_result.html', {'score': score, 'total': total, 'percent': percent, 'passed': percent >= 70, 'results': results})
