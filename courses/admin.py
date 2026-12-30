from django.contrib import admin

from .models import Category, Course, Enrollment, Lesson

admin.site.register(Category)
admin.site.register(Enrollment)


class LessonInline(admin.TabularInline):
    model = Lesson
    extra = 0


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("title", "tutor", "category", "level", "price", "is_published")
    list_filter = ("category", "level", "is_published")
    search_fields = ("title", "tutor__username")
    inlines = [LessonInline]
