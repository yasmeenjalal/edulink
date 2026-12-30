from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404
from rest_framework import generics, serializers
from rest_framework.permissions import AllowAny

from courses.views import get_public_courses
from tutoring import services
from tutoring.models import AvailabilitySlot
from tutoring.views import get_user_bookings

from .permissions import IsStudent
from .serializers import BookingSerializer, CourseDetailSerializer, CourseSerializer


class CourseList(generics.ListAPIView):
    serializer_class = CourseSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        return get_public_courses()


class CourseDetail(generics.RetrieveAPIView):
    serializer_class = CourseDetailSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        return get_public_courses()


class BookingListCreate(generics.ListCreateAPIView):
    serializer_class = BookingSerializer
    permission_classes = [IsStudent]

    def get_queryset(self):  # BR-10
        return get_user_bookings(self.request.user)

    def perform_create(self, serializer):
        slot = get_object_or_404(AvailabilitySlot, pk=serializer.validated_data["slot_id"])
        try:  # نفس منطق الحجز المستخدم في الصفحات
            serializer.instance = services.create_booking(
                self.request.user, slot.pk, serializer.validated_data.get("note", ""))
        except ValidationError as error:
            raise serializers.ValidationError({"detail": error.messages[0]})
