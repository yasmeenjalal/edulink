from django.conf import settings
from django.db import models


class Category(models.Model):
    class Meta:
        verbose_name = "تصنيف"
        verbose_name_plural = "التصنيفات"

    name = models.CharField(max_length=100, unique=True, verbose_name="الاسم")

    def __str__(self):
        return self.name


class Course(models.Model):
    class Level(models.TextChoices):
        BEGINNER = "beginner", "مبتدئ"
        INTERMEDIATE = "intermediate", "متوسط"
        ADVANCED = "advanced", "متقدم"

    tutor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="courses", limit_choices_to={"profile__role": "tutor"}, verbose_name="المدرّس")
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="courses", verbose_name="التصنيف")
    title = models.CharField(max_length=200, verbose_name="العنوان")
    description = models.TextField(verbose_name="الوصف")
    level = models.CharField(max_length=15, choices=Level.choices, default=Level.BEGINNER, verbose_name="المستوى")
    price = models.DecimalField(max_digits=8, decimal_places=2, default=0, verbose_name="السعر")
    is_published = models.BooleanField(default=False, verbose_name="منشور")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاريخ الإنشاء")

    class Meta:
        verbose_name = "كورس"
        verbose_name_plural = "الكورسات"
        ordering = ["-created_at"]

    def __str__(self):
        return self.title


class Lesson(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="lessons", verbose_name="الكورس")
    title = models.CharField(max_length=200, verbose_name="العنوان")
    content = models.TextField(verbose_name="المحتوى")
    order = models.PositiveIntegerField(default=1, verbose_name="الترتيب")

    class Meta:
        verbose_name = "درس"
        verbose_name_plural = "الدروس"
        ordering = ["order", "id"]

    def __str__(self):
        return self.title


class Enrollment(models.Model):
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="enrollments", limit_choices_to={"profile__role": "student"}, verbose_name="الطالب")
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="enrollments", verbose_name="الكورس")
    completed_lessons = models.ManyToManyField(Lesson, blank=True, verbose_name="الدروس المكتملة")
    enrolled_at = models.DateTimeField(auto_now_add=True, verbose_name="تاريخ التسجيل")

    class Meta:
        verbose_name = "تسجيل"
        verbose_name_plural = "التسجيلات"
        constraints = [models.UniqueConstraint(fields=["student", "course"], name="unique_enrollment")]  # BR-2

    @property
    def progress_percentage(self):  # BR-3
        total_lessons = self.course.lessons.count()
        if total_lessons == 0:
            return 0
        completed_count = self.completed_lessons.filter(course=self.course).count()
        return round(completed_count / total_lessons * 100)
