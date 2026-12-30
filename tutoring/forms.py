from django import forms

from .models import AvailabilitySlot


class SlotForm(forms.ModelForm):
    class Meta:
        model = AvailabilitySlot
        fields = ["date", "start_time", "end_time"]
        widgets = {
            "date": forms.DateInput(attrs={"type": "date"}),
            "start_time": forms.TimeInput(attrs={"type": "time"}),
            "end_time": forms.TimeInput(attrs={"type": "time"}),
        }


class ReviewForm(forms.Form):
    rating = forms.IntegerField(label="التقييم (من 1 إلى 5)", min_value=1, max_value=5)
    comment = forms.CharField(label="التعليق", required=False, widget=forms.Textarea(attrs={"rows": 3}))
