"""منطق الحجز كله هنا، لتستخدمه الصفحات والـ API معاً."""
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Avg
from django.utils import timezone

from .models import AvailabilitySlot, Booking, Review

Status = Booking.Status

# (الحالة الحالية، الحالة الجديدة): من يحق له
ALLOWED_TRANSITIONS = {
    (Status.PENDING, Status.CONFIRMED): {"tutor"},
    (Status.PENDING, Status.CANCELLED): {"student", "tutor"},
    (Status.CONFIRMED, Status.DONE): {"tutor"},
    (Status.CONFIRMED, Status.CANCELLED): {"student", "tutor"},
}


@transaction.atomic
def create_booking(student, slot_id, note=""):
    if not student.profile.is_student:  # BR-9
        raise ValidationError("الحجز متاح للطلاب فقط")
    # القفل يمنع طالبين من حجز نفس الوقت في نفس اللحظة
    slot = AvailabilitySlot.objects.select_for_update().get(pk=slot_id)
    if not slot.tutor.profile.is_approved_tutor:  # BR-1
        raise ValidationError("المدرّس غير معتمد")
    if slot.starts_at <= timezone.now():  # BR-6
        raise ValidationError("لا يمكن حجز وقت بدأ أو انتهى")
    if slot.is_booked:  # BR-6
        raise ValidationError("هذا الوقت محجوز")
    return Booking.objects.create(student=student, slot=slot, note=note)


@transaction.atomic
def change_booking_status(booking_id, new_status, acting_user):
    booking = Booking.objects.select_for_update().get(pk=booking_id)
    if acting_user.pk == booking.student_id:
        acting_role = "student"
    elif acting_user.pk == booking.slot.tutor_id:
        acting_role = "tutor"
    else:  # BR-10
        raise ValidationError("هذا الحجز لا يخصك")

    allowed_roles = ALLOWED_TRANSITIONS.get((booking.status, new_status))
    if allowed_roles is None:  # BR-7
        raise ValidationError(f"لا يمكن تغيير الحالة من {booking.get_status_display()} إلى {dict(Status.choices).get(new_status, new_status)}")
    if acting_role not in allowed_roles:
        raise ValidationError("ليست لديك صلاحية لهذا الإجراء")
    if new_status == Status.DONE and timezone.now() < booking.slot.ends_at:
        raise ValidationError("لا يمكن إنهاء الجلسة قبل انتهاء وقتها")
    is_cancelling_confirmed = booking.status == Status.CONFIRMED and new_status == Status.CANCELLED
    if is_cancelling_confirmed and timezone.now() >= booking.slot.starts_at:
        raise ValidationError("لا يمكن الإلغاء بعد بدء الجلسة")

    booking.status = new_status
    booking.save(update_fields=["status"])
    return booking


def create_review(student, booking, rating, comment=""):
    if booking.student_id != student.pk:  # BR-10
        raise ValidationError("هذا الحجز لا يخصك")
    review = Review(booking=booking, rating=rating, comment=comment)
    review.full_clean()  # يتحقق من done ومن عدم التكرار
    review.save()
    return review


def get_tutor_average_rating(tutor):
    result = Review.objects.filter(booking__slot__tutor=tutor).aggregate(average=Avg("rating"))
    return result["average"] or 0
