from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.utils import timezone

from .models import OperationLocation, ServiceRequest


class RegistrationForm(UserCreationForm):
    first_name = forms.CharField(label="Имя", max_length=150, required=False)
    last_name = forms.CharField(label="Фамилия", max_length=150, required=False)
    email = forms.EmailField(label="Email", required=False)

    class Meta:
        model = User
        fields = ["username", "first_name", "last_name", "email", "password1", "password2"]


class RuntimeExportForm(forms.Form):
    date_from = forms.DateField(
        label="Дата начала",
        widget=forms.DateInput(attrs={"type": "date", "class": "control-input"}),
    )
    date_to = forms.DateField(
        label="Дата окончания",
        widget=forms.DateInput(attrs={"type": "date", "class": "control-input"}),
    )

    def clean(self):
        cleaned_data = super().clean()
        date_from = cleaned_data.get("date_from")
        date_to = cleaned_data.get("date_to")
        if date_from and date_to and date_from > date_to:
            raise forms.ValidationError("Дата начала не может быть позже даты окончания.")
        return cleaned_data


class RuntimeSelectionForm(forms.Form):
    location = forms.ModelChoiceField(
        label="Локация эксплуатации",
        queryset=OperationLocation.objects.none(),
        empty_label="Выберите локацию",
        widget=forms.Select(attrs={"class": "control-input"}),
    )
    meter_date = forms.DateField(
        label="Дата наработки",
        initial=timezone.localdate,
        widget=forms.DateInput(attrs={"type": "date", "class": "control-input"}),
    )

    def __init__(self, *args, locations=None, **kwargs):
        super().__init__(*args, **kwargs)
        if locations is not None:
            self.fields["location"].queryset = locations


class ServiceRequestForm(forms.ModelForm):
    class Meta:
        model = ServiceRequest
        fields = ["contact_name", "company", "phone", "email", "equipment", "message"]
        widgets = {
            "contact_name": forms.TextInput(attrs={"placeholder": "ФИО"}),
            "company": forms.TextInput(attrs={"placeholder": "Организация"}),
            "phone": forms.TextInput(attrs={"placeholder": "+7 ..."}),
            "email": forms.EmailInput(attrs={"placeholder": "name@company.ru"}),
            "equipment": forms.TextInput(attrs={"placeholder": "ПДМ, шахтный автосамосвал, буровая установка"}),
            "message": forms.Textarea(attrs={"rows": 4, "placeholder": "Опишите задачу, неисправность или тип работ"}),
        }
