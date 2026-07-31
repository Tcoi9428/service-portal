from decimal import Decimal, InvalidOperation

from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.utils import timezone

from .models import (
    EngineeringActualFormat,
    EngineeringComplexityGroup,
    EngineeringDocumentEntry,
    EngineeringDocumentKind,
    EngineeringMonthlyCoefficient,
    EngineeringNoveltyGroup,
    EngineeringSpecialCondition,
    OperationLocation,
    ServiceRequest,
)


MONTH_CHOICES = [(month, f"{month:02d}") for month in range(1, 13)]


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


class EngineeringDocumentEntryForm(forms.ModelForm):
    kl_quantity = forms.CharField(
        label="Количество Кл.",
        required=False,
        widget=forms.TextInput(
            attrs={
                "class": "engineering-cell-control",
                "inputmode": "decimal",
                "placeholder": "0,000",
            }
        ),
    )

    class Meta:
        model = EngineeringDocumentEntry
        fields = [
            "drawing_name",
            "drawing_designation",
            "special_condition",
            "document_kind",
            "actual_format",
            "novelty_group",
            "complexity_group",
            "kl_quantity",
        ]
        widgets = {
            "drawing_name": forms.TextInput(attrs={"class": "engineering-cell-control", "placeholder": "Наименование чертежа"}),
            "drawing_designation": forms.TextInput(attrs={"class": "engineering-cell-control", "placeholder": "Обозначение"}),
            "special_condition": forms.Select(attrs={"class": "engineering-cell-control"}),
            "document_kind": forms.Select(attrs={"class": "engineering-cell-control"}),
            "actual_format": forms.Select(attrs={"class": "engineering-cell-control"}),
            "novelty_group": forms.Select(attrs={"class": "engineering-cell-control"}),
            "complexity_group": forms.Select(attrs={"class": "engineering-cell-control"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["document_kind"].queryset = EngineeringDocumentKind.objects.filter(is_active=True)
        self.fields["actual_format"].queryset = EngineeringActualFormat.objects.filter(is_active=True)
        self.fields["novelty_group"].queryset = EngineeringNoveltyGroup.objects.filter(is_active=True)
        self.fields["complexity_group"].queryset = EngineeringComplexityGroup.objects.filter(is_active=True)
        self.fields["special_condition"].queryset = EngineeringSpecialCondition.objects.filter(is_active=True)

    def clean_kl_quantity(self):
        raw_value = str(self.cleaned_data.get("kl_quantity") or "").strip().replace(",", ".")
        if not raw_value:
            return None
        try:
            return Decimal(raw_value)
        except InvalidOperation as exc:
            raise forms.ValidationError("Введите числовое значение, например 0,5 или 0,135.") from exc


class EngineeringPeriodForm(forms.Form):
    reporting_month = forms.ChoiceField(
        label="Месяц",
        choices=MONTH_CHOICES,
        widget=forms.Select(attrs={"class": "control-input"}),
    )
    reporting_year = forms.IntegerField(
        label="Год",
        min_value=2000,
        max_value=2100,
        widget=forms.NumberInput(attrs={"class": "control-input"}),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        today = timezone.localdate()
        self.fields["reporting_month"].initial = today.month
        self.fields["reporting_year"].initial = today.year


class EngineeringMonthlyCoefficientForm(forms.ModelForm):
    reporting_month = forms.ChoiceField(
        label="Месяц",
        choices=MONTH_CHOICES,
        widget=forms.Select(attrs={"class": "control-input"}),
    )
    stage_coefficient = forms.CharField(
        label="Коэффициент стадийности",
        widget=forms.TextInput(
            attrs={
                "class": "control-input",
                "inputmode": "decimal",
                "placeholder": "0,00",
            }
        ),
    )

    class Meta:
        model = EngineeringMonthlyCoefficient
        fields = ["reporting_month", "reporting_year", "stage_coefficient", "inflation_rate", "comment"]
        widgets = {
            "reporting_year": forms.NumberInput(attrs={"class": "control-input"}),
            "inflation_rate": forms.NumberInput(attrs={"class": "control-input", "step": "any", "placeholder": "0,00"}),
            "comment": forms.TextInput(attrs={"class": "control-input", "placeholder": "Комментарий"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        today = timezone.localdate()
        self.fields["reporting_month"].initial = today.month
        self.fields["reporting_year"].initial = today.year

    def clean_stage_coefficient(self):
        raw_value = str(self.cleaned_data.get("stage_coefficient") or "").strip().replace(",", ".")
        if not raw_value:
            raise forms.ValidationError("Введите коэффициент стадийности.")
        try:
            return Decimal(raw_value)
        except InvalidOperation as exc:
            raise forms.ValidationError("Введите числовое значение, например 0,5 или 1,125.") from exc


class EngineeringPerformancePeriodForm(forms.Form):
    performance_month = forms.ChoiceField(
        label="Месяц",
        choices=MONTH_CHOICES,
        widget=forms.Select(attrs={"class": "control-input"}),
    )
    performance_year = forms.IntegerField(
        label="Год",
        min_value=2000,
        max_value=2100,
        widget=forms.NumberInput(attrs={"class": "control-input"}),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        today = timezone.localdate()
        self.fields["performance_month"].initial = today.month
        self.fields["performance_year"].initial = today.year
