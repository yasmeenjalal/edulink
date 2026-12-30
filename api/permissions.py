from rest_framework.permissions import BasePermission


class IsStudent(BasePermission):
    message = "هذه العملية متاحة للطلاب فقط"

    def has_permission(self, request, view):
        profile = getattr(request.user, "profile", None)  # الزائر والمدير بلا ملف
        return profile is not None and profile.is_student
