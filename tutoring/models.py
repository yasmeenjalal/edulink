from datetime import datetime

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone


class AvailabilitySlot(models.Model):
    tutor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="slots", limit_choices_to={"profile__role": "tutor"}, verbose_name="المدرّس")
    date = models.DateField(verbose_name="التاريخ")
    start_time = models.TimeField(verbose_name="وقت البداية")
    end_time = models.TimeField(verbose_name="وقت النهاية")

    class Meta:
        verbose_name = "موعد متاح"
        verbose_name_plural = "المواعيد المتاحة"
        ordering = ["date", "start_time"]

    def __str__(self):
        return f"{self.tutor} | {self.date} {self.start_time}-{self.end_time}"

    @property
    def starts_at(self):
        return timezone.make_aware(datetime.combine(self.date, self.start_time))

    @property
    def ends_at(self):
        return timezone.make_aware(datetime.combine(self.date, self.end_time))

    @property
    def is_booked(self):
        return self.bookings.exclude(status=Booking.Status.CANCELLED).exists()

    def clean(self):
        if not (self.date and self.start_time and self.end_time):
            return
        if self.end_time <= self.start_time:  # BR-4
            raise ValidationError("وقت النهاية يجب أن يكون بعد وقت البداية")
        if self.starts_at <= timezone.now():  # BR-4
            raise ValidationError("لا يمكن إضافة وقت في الماضي")
        if self.pk and self.is_booked:
            raise ValidationError("لا يمكن تعديل وقت محجوز")
        overlapping_slots = AvailabilitySlot.objects.filter(
            tutor_id=self.tutor_id, date=self.date,
            start_time__lt=self.end_time, end_time__gt=self.start_time,
        ).exclude(pk=self.pk)
        if overlapping_slots.exists():  # BR-5
            raise ValidationError("هذا الوقت يتداخل مع وقت آخر")


class Booking(models.Model):
    class Meta:
        verbose_name = "حجز"
        verbose_name_plural = "الحجوزات"

    class Status(models.TextChoices):
        PENDING = "pending", "قيد الانتظار"
        CONFIRMED = "confirmed", "مؤكد"
        CANCELLED = "cancelled", "ملغى"
        DONE = "done", "منتهٍ"

    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="bookings", verbose_name="الطالب")
    slot = models.ForeignKey(AvailabilitySlot, on_delete=models.PROTECT, related_name="bookings", verbose_name="الموعد")
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING, verbose_name="الحالة")
    note = models.TextField(blank=True, verbose_name="ملاحظة")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاريخ الإنشاء")

    def __str__(self):
        return f"{self.student} - {self.slot} ({self.get_status_display()})"


class Review(models.Model):
    class Meta:
        verbose_name = "تقييم"
        verbose_name_plural = "التقييمات"

    booking = models.OneToOneField(Booking, on_delete=models.CASCADE, related_name="review", verbose_name="الحجز")  # BR-8
    rating = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)], verbose_name="التقييم")
    comment = models.TextField(blank=True, verbose_name="التعليق")

    def clean(self):
        if self.booking_id and self.booking.status != Booking.Status.DONE:
            raise ValidationError("التقييم متاح فقط بعد انتهاء الجلسة")
