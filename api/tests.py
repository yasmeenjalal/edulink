import datetime as dt

from django.contrib.auth.models import User
from django.utils import timezone
from rest_framework.test import APITestCase

from accounts.models import Profile
from courses.models import Category, Course
from tutoring.models import AvailabilitySlot


def make_user(name, role, approved=False):
    user = User.objects.create_user(name, password="pass12345")
    Profile.objects.create(user=user, role=role, is_approved=approved)
    return user


class ApiTests(APITestCase):
    def setUp(self):
        self.student = make_user("student", "student")
        self.tutor = make_user("tutor", "tutor", True)
        category = Category.objects.create(name="برمجة")
        self.course = Course.objects.create(tutor=self.tutor, category=category, title="a", description="d", is_published=True)
        self.hidden = Course.objects.create(tutor=self.tutor, category=category, title="b", description="d")
        self.slot = AvailabilitySlot.objects.create(
            tutor=self.tutor, date=timezone.localdate() + dt.timedelta(days=2),
            start_time=dt.time(10), end_time=dt.time(11))

    def test_public_courses(self):
        self.assertEqual(len(self.client.get("/api/courses/").json()), 1)
        self.assertEqual(self.client.get(f"/api/courses/{self.course.pk}/").status_code, 200)
        self.assertEqual(self.client.get(f"/api/courses/{self.hidden.pk}/").status_code, 404)

    def test_only_students_book(self):
        self.assertEqual(self.client.get("/api/bookings/").status_code, 403)
        for user in [self.tutor, User.objects.create_superuser("boss", "b@b.com", "pass12345")]:
            self.client.force_authenticate(user)
            self.assertEqual(self.client.post("/api/bookings/", {"slot": self.slot.pk}).status_code, 403)

    def test_booking(self):
        self.client.force_authenticate(self.student)
        self.assertEqual(self.client.post("/api/bookings/", {"slot": self.slot.pk}).status_code, 201)
        self.assertEqual(self.client.post("/api/bookings/", {"slot": self.slot.pk}).status_code, 400)
        self.assertEqual(self.client.post("/api/bookings/", {"slot": 999}).status_code, 404)
        self.assertEqual(self.client.post("/api/bookings/", {}).status_code, 400)
        self.assertEqual(len(self.client.get("/api/bookings/").json()), 1)

    def test_admin_status_url_is_not_500(self):
        self.client.force_login(User.objects.create_superuser("boss", "b@b.com", "pass12345"))
        self.assertEqual(self.client.post("/tutors/bookings/1/confirmed/").status_code, 403)
