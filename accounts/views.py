from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from .forms import ProfileForm, RegisterForm


def register(request):
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "تم إنشاء الحساب بنجاح")
        return redirect("accounts:profile")
    return render(request, "accounts/form.html", {"form": form, "page_title": "إنشاء حساب"})


@login_required
def edit_profile(request):
    profile = getattr(request.user, "profile", None)
    if profile is None:  # حساب المدير بلا ملف شخصي
        return redirect("home")
    form = None
    if profile.is_tutor:
        form = ProfileForm(request.POST or None, instance=profile)
        if request.method == "POST" and form.is_valid():
            form.save()
            messages.success(request, "تم حفظ التعديلات")
            return redirect("accounts:profile")
    return render(request, "accounts/form.html", {"form": form, "page_title": "ملفي الشخصي"})
