from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.db import transaction

from .models import Profile


class RegisterForm(UserCreationForm):
    role = forms.ChoiceField(label="نوع الحساب", choices=Profile.Role.choices)

    @transaction.atomic
    def save(self, commit=True):
        user = super().save()
        Profile.objects.create(user=user, role=self.cleaned_data["role"])
        return user


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ["specialization", "hourly_rate"]
