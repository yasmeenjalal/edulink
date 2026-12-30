from django.contrib import admin

from .models import AvailabilitySlot, Booking, Review


@admin.register(AvailabilitySlot)
class AvailabilitySlotAdmin(admin.ModelAdmin):
    list_display = ("tutor", "date", "start_time", "end_time")
    list_filter = ("date",)
    search_fields = ("tutor__username",)


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ("student", "slot", "status", "created_at")
    list_filter = ("status",)
    search_fields = ("student__username", "slot__tutor__username")
    # حتى لا تتجاوز لوحة الإدارة قواعد الحجز
    readonly_fields = ("student", "slot", "status")

    def has_add_permission(self, request):
        return False


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("booking", "rating")
    list_filter = ("rating",)
    search_fields = ("comment",)
