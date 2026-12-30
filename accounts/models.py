from django.conf import settings
from django.db import models


class Profile(models.Model):
    class Meta:
        verbose_name = "ملف شخصي"
        verbose_name_plural = "الملفات الشخصية"

    class Role(models.TextChoices):
        STUDENT = "student", "طالب"
        TUTOR = "tutor", "مدرّس"

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile", verbose_name="المستخدم")
    role = models.CharField(max_length=10, choices=Role.choices, default=Role.STUDENT, verbose_name="نوع الحساب")
    is_approved = models.BooleanField(default=False, verbose_name="معتمد")
    specialization = models.CharField(max_length=100, blank=True, verbose_name="التخصص")
    hourly_rate = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True, verbose_name="سعر الساعة")
    last_activity = models.DateTimeField(null=True, blank=True, verbose_name="آخر نشاط")

    def __str__(self):
        return f"{self.user.username} ({self.get_role_display()})"

    @property
    def is_student(self):
        return self.role == self.Role.STUDENT

    @property
    def is_tutor(self):
        return self.role == self.Role.TUTOR

    @property
    def is_approved_tutor(self):
        return self.is_tutor and self.is_approved
