from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied


def role_required(required_role):
    """مثال: @role_required("tutor")"""
    def decorator(view_function):
        @login_required
        @wraps(view_function)
        def wrapper(request, *args, **kwargs):
            profile = getattr(request.user, "profile", None)
            if profile is None or profile.role != required_role:
                raise PermissionDenied
            return view_function(request, *args, **kwargs)
        return wrapper
    return decorator
