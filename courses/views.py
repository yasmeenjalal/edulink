from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render

from accounts.decorators import role_required
from tutoring.services import get_tutor_average_rating

from .forms import CourseForm, LessonForm
from .models import Category, Course, Enrollment, Lesson

COURSES_PER_PAGE = 6
FAVORITES_KEY = "favorite_course_ids"


def get_public_courses():  # BR-1
    return Course.objects.filter(
        is_published=True, tutor__profile__role="tutor", tutor__profile__is_approved=True,
    ).select_related("category", "tutor")


def course_list(request):
    courses = get_public_courses()
    search_text = request.GET.get("q", "").strip()
    category_id = request.GET.get("category", "")
    level = request.GET.get("level", "")
    if search_text:
        courses = courses.filter(Q(title__icontains=search_text) | Q(description__icontains=search_text))
    if category_id.isdecimal():
        courses = courses.filter(category_id=category_id)
    if level:
        courses = courses.filter(level=level)
    query_parameters = request.GET.copy()
    query_parameters.pop("page", None)
    return render(request, "courses/list.html", {
        "page": Paginator(courses, COURSES_PER_PAGE).get_page(request.GET.get("page")),
        "categories": Category.objects.all(), "levels": Course.Level.choices,
        "search_text": search_text, "category_id": category_id, "level": level,
        "query_string": query_parameters.urlencode(),
    })


def find_enrollment(user, course):
    if not user.is_authenticated:
        return None
    return Enrollment.objects.filter(student=user, course=course).first()


def course_detail(request, course_id):
    course = get_object_or_404(Course, pk=course_id)
    enrollment = find_enrollment(request.user, course)
    is_owner = course.tutor == request.user
    if not (enrollment or is_owner or get_public_courses().filter(pk=course.pk).exists()):
        raise Http404
    return render(request, "courses/detail.html", {
        "course": course, "enrollment": enrollment, "is_owner": is_owner,
        "lessons": course.lessons.all(),
        "tutor_rating": get_tutor_average_rating(course.tutor),
        "is_favorite": course.pk in request.session.get(FAVORITES_KEY, []),
    })


@role_required("student")
def enroll(request, course_id):
    course = get_object_or_404(get_public_courses(), pk=course_id)
    if request.method == "POST":
        _, is_new = Enrollment.objects.get_or_create(student=request.user, course=course)  # BR-2
        if is_new:
            messages.success(request, "تم تسجيلك في الكورس")
        else:
            messages.warning(request, "أنت مسجّل في هذا الكورس مسبقاً")
    return redirect("courses:detail", course.pk)


@role_required("student")
def toggle_favorite(request, course_id):
    course = get_object_or_404(get_public_courses(), pk=course_id)
    if request.method == "POST":
        favorite_ids = request.session.get(FAVORITES_KEY, [])
        if course.pk in favorite_ids:
            favorite_ids.remove(course.pk)
        else:
            favorite_ids.append(course.pk)
        request.session[FAVORITES_KEY] = favorite_ids
    return redirect("courses:detail", course.pk)


@role_required("student")
def my_courses(request):
    favorite_ids = request.session.get(FAVORITES_KEY, [])
    return render(request, "courses/my_courses.html", {
        "enrollments": request.user.enrollments.select_related("course"),
        "favorite_courses": get_public_courses().filter(pk__in=favorite_ids),
    })


def lesson_detail(request, lesson_id):
    lesson = get_object_or_404(Lesson, pk=lesson_id)
    enrollment = find_enrollment(request.user, lesson.course)
    if not request.user.is_authenticated:
        return redirect("accounts:login")
    if not (enrollment or lesson.course.tutor == request.user):
        raise Http404
    if request.method == "POST" and enrollment:
        enrollment.completed_lessons.add(lesson)
        messages.success(request, "أحسنت، تم إكمال الدرس")
        return redirect("courses:lesson", lesson.pk)
    lessons = list(lesson.course.lessons.all())
    next_index = lessons.index(lesson) + 1
    return render(request, "courses/lesson.html", {
        "lesson": lesson, "enrollment": enrollment,
        "is_completed": bool(enrollment) and enrollment.completed_lessons.filter(pk=lesson.pk).exists(),
        "next_lesson": lessons[next_index] if next_index < len(lessons) else None,
    })


# ---------- صفحات المدرّس (BR-10: كل مدرّس يعدّل ما يملكه فقط) ----------
@role_required("tutor")
def manage_courses(request):
    return render(request, "courses/manage.html", {"courses": request.user.courses.all()})


def save_form(request, form, page_title, success_url_name):
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "تم الحفظ بنجاح")
        return redirect(success_url_name)
    return render(request, "courses/form.html", {"form": form, "page_title": page_title})


@role_required("tutor")
def edit_course(request, course_id=None):
    if course_id:
        course = get_object_or_404(Course, pk=course_id, tutor=request.user)
    else:
        course = Course(tutor=request.user)
    form = CourseForm(request.POST or None, instance=course)
    return save_form(request, form, "بيانات الكورس", "courses:manage")


@role_required("tutor")
def edit_lesson(request, course_id=None, lesson_id=None):
    if lesson_id:
        lesson = get_object_or_404(Lesson, pk=lesson_id, course__tutor=request.user)
    else:
        lesson = Lesson(course=get_object_or_404(Course, pk=course_id, tutor=request.user))
    form = LessonForm(request.POST or None, instance=lesson)
    return save_form(request, form, "بيانات الدرس", "courses:manage")


def confirm_delete(request, item):
    if request.method == "POST":
        item.delete()
        messages.success(request, "تم الحذف")
        return redirect("courses:manage")
    return render(request, "courses/delete.html", {"item": item})


@role_required("tutor")
def delete_course(request, course_id):
    return confirm_delete(request, get_object_or_404(Course, pk=course_id, tutor=request.user))


@role_required("tutor")
def delete_lesson(request, lesson_id):
    return confirm_delete(request, get_object_or_404(Lesson, pk=lesson_id, course__tutor=request.user))
