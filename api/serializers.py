from rest_framework import serializers

from courses.models import Course, Lesson
from tutoring.models import Booking


class LessonSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lesson
        fields = ["id", "title", "order"]  # المحتوى للمسجلين فقط، فلا نعرضه للعامة


class CourseSerializer(serializers.ModelSerializer):
    tutor = serializers.CharField(source="tutor.username", read_only=True)
    category = serializers.CharField(source="category.name", read_only=True)

    class Meta:
        model = Course
        fields = ["id", "title", "description", "level", "price", "tutor", "category"]


class CourseDetailSerializer(CourseSerializer):
    lessons = LessonSerializer(many=True, read_only=True)

    class Meta(CourseSerializer.Meta):
        fields = CourseSerializer.Meta.fields + ["lessons"]


class BookingSerializer(serializers.ModelSerializer):
    slot = serializers.IntegerField(source="slot_id", min_value=1)
    tutor = serializers.CharField(source="slot.tutor.username", read_only=True)
    date = serializers.DateField(source="slot.date", read_only=True)
    start_time = serializers.TimeField(source="slot.start_time", read_only=True)
    end_time = serializers.TimeField(source="slot.end_time", read_only=True)

    class Meta:
        model = Booking
        fields = ["id", "slot", "tutor", "date", "start_time", "end_time", "status", "note"]
        read_only_fields = ["status"]
