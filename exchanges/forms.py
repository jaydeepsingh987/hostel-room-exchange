from django import forms

from .models import ExchangeRequest


class ExchangeRequestForm(forms.ModelForm):
    class Meta:
        model = ExchangeRequest
        fields = ("message",)
        widgets = {
            "message": forms.Textarea(attrs={
                "rows": 3,
                "placeholder": "Add a short note to introduce your exchange request (optional).",
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = "form-control"
