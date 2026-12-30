from django.urls import path

from . import views

app_name = "courses"

urlpatterns = [
    path("", views.course_list, name="list"),
    path("<int:course_id>/", views.course_detail, name="detail"),
    path("<int:course_id>/enroll/", views.enroll, name="enroll"),
    path("<int:course_id>/favorite/", views.toggle_favorite, name="favorite"),
    path("mine/", views.my_courses, name="mine"),
    path("lessons/<int:lesson_id>/", views.lesson_detail, name="lesson"),
    path("manage/", views.manage_courses, name="manage"),
    path("new/", views.edit_course, name="create"),
    path("<int:course_id>/edit/", views.edit_course, name="edit"),
    path("<int:course_id>/delete/", views.delete_course, name="delete"),
    path("<int:course_id>/lessons/new/", views.edit_lesson, name="lesson_create"),
    path("lessons/<int:lesson_id>/edit/", views.edit_lesson, name="lesson_edit"),
    path("lessons/<int:lesson_id>/delete/", views.delete_lesson, name="lesson_delete"),
]
