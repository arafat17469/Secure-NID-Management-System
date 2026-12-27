from django import forms
from django.utils.timezone import localdate


class Details(forms.Form):
    name = forms.CharField(label="Full name", max_length=100)
    birth = forms.DateField(label="Date of birth", widget=forms.DateInput(
        format="%Y-%m-%d", attrs={"type": "date"}))
    address = forms.CharField(max_length=200, widget=forms.Textarea(attrs={"rows": 3}))
    revision = forms.IntegerField(widget=forms.HiddenInput, initial=0)

    def clean_birth(self):
        date = self.cleaned_data["birth"]
        if date.year < 1900 or date > localdate():
            raise forms.ValidationError("Use a date from 1900 through today.")
        return date.isoformat()
