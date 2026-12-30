from django.contrib import admin

from .models import Profile


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "role", "is_approved", "specialization", "last_activity")
    list_filter = ("role", "is_approved")
    search_fields = ("user__username", "specialization")
    actions = ["approve_tutors"]

    @admin.action(description="اعتماد المدرّسين المحددين")
    def approve_tutors(self, request, queryset):
        approved_count = queryset.filter(role=Profile.Role.TUTOR).update(is_approved=True)
        self.message_user(request, f"تم اعتماد {approved_count} مدرّس")
