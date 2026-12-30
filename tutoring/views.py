from django.contrib import messages
from django.core.exceptions import PermissionDenied, ValidationError
from django.db.models import ProtectedError
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from accounts.decorators import role_required
from accounts.models import Profile

from . import services
from .forms import ReviewForm, SlotForm
from .models import AvailabilitySlot, Booking, Review


def get_approved_tutors():  # BR-1
    return Profile.objects.filter(role=Profile.Role.TUTOR, is_approved=True).select_related("user")


def tutor_list(request):
    tutors = list(get_approved_tutors())
    for tutor in tutors:
        tutor.average_rating = services.get_tutor_average_rating(tutor.user)
    return render(request, "tutoring/tutors.html", {"tutors": tutors})


def tutor_detail(request, tutor_id):
    tutor = get_object_or_404(get_approved_tutors(), user_id=tutor_id)
    upcoming_slots = tutor.user.slots.filter(date__gte=timezone.localdate())
    available_slots = [slot for slot in upcoming_slots if slot.starts_at > timezone.now() and not slot.is_booked]
    return render(request, "tutoring/tutor.html", {
        "tutor": tutor, "slots": available_slots,
        "average_rating": services.get_tutor_average_rating(tutor.user),
        "reviews": Review.objects.filter(booking__slot__tutor=tutor.user).select_related("booking__student"),
    })


@role_required("student")
def book_slot(request, slot_id):
    slot = get_object_or_404(AvailabilitySlot, pk=slot_id)
    if request.method == "POST":
        try:
            services.create_booking(request.user, slot.pk, request.POST.get("note", ""))
            messages.success(request, "تم إرسال طلب الحجز")
            return redirect("tutoring:bookings")
        except ValidationError as error:
            messages.error(request, error.messages[0])
    return redirect("tutoring:tutor", slot.tutor_id)


def get_user_bookings(user):  # BR-10
    bookings = Booking.objects.select_related("slot__tutor", "student", "review").order_by("-created_at")
    if user.profile.is_tutor:
        return bookings.filter(slot__tutor=user)
    return bookings.filter(student=user)


@role_required("student")
def student_bookings(request):
    return render(request, "tutoring/bookings.html", {"bookings": get_user_bookings(request.user)})


@role_required("tutor")
def dashboard(request):
    bookings = get_user_bookings(request.user)
    return render(request, "tutoring/bookings.html", {
        "bookings": bookings, "is_dashboard": True,
        "courses_count": request.user.courses.count(), "bookings_count": bookings.count(),
        "average_rating": services.get_tutor_average_rating(request.user),
    })


def change_status(request, booking_id, new_status):
    if not request.user.is_authenticated:
        return redirect("accounts:login")
    if not hasattr(request.user, "profile"):
        raise PermissionDenied
    booking = get_object_or_404(get_user_bookings(request.user), pk=booking_id)
    if request.method == "POST":
        try:
            services.change_booking_status(booking.pk, new_status, request.user)
            messages.success(request, "تم تحديث حالة الحجز")
        except ValidationError as error:
            messages.error(request, error.messages[0])
    return redirect("tutoring:dashboard" if request.user.profile.is_tutor else "tutoring:bookings")


@role_required("student")
def add_review(request, booking_id):
    booking = get_object_or_404(Booking, pk=booking_id, student=request.user)
    form = ReviewForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        try:
            services.create_review(request.user, booking, **form.cleaned_data)
            messages.success(request, "شكراً على تقييمك")
            return redirect("tutoring:bookings")
        except ValidationError as error:
            messages.error(request, error.messages[0])
    return render(request, "courses/form.html", {"form": form, "page_title": "تقييم الجلسة"})


@role_required("tutor")
def manage_slots(request):
    form = SlotForm(request.POST or None, instance=AvailabilitySlot(tutor=request.user))
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "تمت إضافة الموعد")
        return redirect("tutoring:slots")
    return render(request, "tutoring/slots.html", {"form": form, "slots": request.user.slots.all()})


@role_required("tutor")
def delete_slot(request, slot_id):
    slot = get_object_or_404(AvailabilitySlot, pk=slot_id, tutor=request.user)
    if request.method == "POST":
        try:
            slot.delete()
            messages.success(request, "تم حذف الموعد")
        except ProtectedError:
            messages.error(request, "لا يمكن حذف موعد له سجل حجوزات")
    return redirect("tutoring:slots")
