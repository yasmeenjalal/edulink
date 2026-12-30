from django.urls import path

from . import views

app_name = "tutoring"

urlpatterns = [
    path("", views.tutor_list, name="tutors"),
    path("<int:tutor_id>/", views.tutor_detail, name="tutor"),
    path("slots/", views.manage_slots, name="slots"),
    path("slots/<int:slot_id>/delete/", views.delete_slot, name="delete_slot"),
    path("slots/<int:slot_id>/book/", views.book_slot, name="book"),
    path("bookings/", views.student_bookings, name="bookings"),
    path("bookings/<int:booking_id>/review/", views.add_review, name="review"),
    path("bookings/<int:booking_id>/<str:new_status>/", views.change_status, name="status"),
    path("dashboard/", views.dashboard, name="dashboard"),
]
