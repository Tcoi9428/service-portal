import csv
from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.forms import formset_factory
from django.db.models import Q
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from io import BytesIO
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from .forms import (
    EngineeringDocumentEntryForm,
    EngineeringMonthlyCoefficientForm,
    EngineeringPerformancePeriodForm,
    EngineeringPeriodForm,
    RegistrationForm,
    RuntimeExportForm,
    RuntimeSelectionForm,
)
from .models import (
    CompanyActivityLocation,
    ContractorContact,
    Department,
    Document,
    DocumentCategory,
    Employee,
    EngineeringComplexityCoefficient,
    EngineeringDirection,
    EngineeringDocumentEntry,
    EngineeringDocumentKind,
    EngineeringDocumentKindPrice,
    EngineeringEmployeePerformanceAverage,
    EngineeringEmployeePerformanceCoefficient,
    EngineeringFormatCoefficient,
    EngineeringMonthlyCoefficient,
    EngineeringPerformanceCoefficient,
    EngineeringSpecialCondition,
    EngineeringPageContent,
    Equipment,
    GalleryAlbum,
    NewsPost,
    OperationLocation,
    RuntimeEntry,
    ServicePageContent,
    ServiceWork,
    UserSiteAccess,
    UsefulLink,
)


def home(request):
    context = {
        "featured_news": NewsPost.objects.filter(is_published=True, is_featured=True).first(),
        "latest_news": NewsPost.objects.filter(is_published=True)[:4],
        "links": UsefulLink.objects.filter(is_visible=True)[:6],
        "documents": Document.objects.filter(is_public=True)[:5],
        "departments": Department.objects.all()[:5],
        "albums": GalleryAlbum.objects.filter(is_visible=True)[:3],
    }
    return render(request, "portal/home.html", context)


def about(request):
    return redirect("portal:about_service")


def about_service(request):
    service_content = ServicePageContent.objects.filter(is_active=True).first()
    if service_content is None:
        service_content = ServicePageContent()
    activity_locations = CompanyActivityLocation.objects.filter(is_active=True)
    activity_map_points = [
        {
            "city": location.city,
            "region": location.region,
            "equipment_count": location.equipment_count,
            "equipment_types": location.equipment_types,
            "coordinates": [float(location.longitude), float(location.latitude)],
            "marker_color": location.marker_color,
            "marker_icon": location.marker_icon,
            "label_position": location.label_position,
        }
        for location in activity_locations
    ]
    return render(
        request,
        "portal/about.html",
        {
            "activity_locations": activity_locations,
            "activity_map_points": activity_map_points,
            "service_content": service_content,
            "service_works": ServiceWork.objects.filter(is_visible=True),
            "yandex_maps_api_key": settings.YANDEX_MAPS_API_KEY,
            "yandex_map_center": settings.YANDEX_MAP_CENTER,
            "yandex_map_zoom": settings.YANDEX_MAP_ZOOM,
        },
    )


def engineering(request):
    content = EngineeringPageContent.objects.filter(is_active=True).first()
    if content is None:
        content = EngineeringPageContent()
    directions = EngineeringDirection.objects.filter(is_visible=True)
    return render(
        request,
        "portal/engineering.html",
        {
            "content": content,
            "directions": directions,
        },
    )


def register(request):
    if request.method == "POST":
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            UserSiteAccess.objects.get_or_create(user=user)
            login(request, user)
            messages.success(request, "Регистрация завершена. Доступ к участкам настраивается администратором.")
            return redirect("portal:runtime_dashboard")
    else:
        form = RegistrationForm()
    return render(request, "registration/register.html", {"form": form})


def user_employee(user):
    return user.employee_profile if hasattr(user, "employee_profile") else None


def has_engineering_document_access(user):
    if user.is_superuser:
        return True
    employee = user_employee(user)
    return bool(
        employee
        and employee.department
        and employee.department.title.strip().casefold() == "инженерно-конструкторский отдел"
    )


def has_engineering_coefficients_access(user):
    if user.is_superuser:
        return True
    employee = user_employee(user)
    if not (
        employee
        and employee.department
        and employee.department.title.strip().casefold() == "инженерно-конструкторский отдел"
    ):
        return False
    position = employee.position.strip().casefold()
    return "руковод" in position or "начальник" in position


def engineering_department_employees():
    return Employee.objects.filter(
        is_visible=True,
        department__title__iexact="Инженерно-конструкторский отдел",
    ).order_by("full_name")


def parse_decimal_value(raw_value):
    return Decimal(str(raw_value or "").strip().replace(",", "."))


def average_decimal(values):
    if not values:
        return Decimal("0")
    return (sum(values, Decimal("0")) / Decimal(len(values))).quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)


def engineering_monthly_coefficient(reporting_year, reporting_month):
    return (
        EngineeringMonthlyCoefficient.objects.filter(
            reporting_year=int(reporting_year),
            reporting_month=int(reporting_month),
        )
        .first()
    )


def engineering_monthly_coefficients_payload():
    coefficients = EngineeringMonthlyCoefficient.objects.all()
    return {
        f"{item.reporting_year}-{item.reporting_month}": {
            "stage_coefficient": str(item.stage_coefficient),
            "inflation_rate": str(item.inflation_rate),
        }
        for item in coefficients
    }


def engineering_calculation_payload():
    return {
        "document_kinds": {
            str(item.id): {
                "collection_format": item.collection_format,
                "price": str(getattr(item, "price_setting", None).price)
                if hasattr(item, "price_setting")
                else "",
            }
            for item in EngineeringDocumentKind.objects.prefetch_related("price_setting")
        },
        "format_coefficients": {
            f"{item.collection_format}|{item.actual_format}": str(item.coefficient)
            for item in EngineeringFormatCoefficient.objects.all()
        },
        "special_conditions": {
            str(item.id): str(item.weight)
            for item in EngineeringSpecialCondition.objects.all()
        },
        "complexity_coefficients": {
            f"{item.document_kind_id}|{item.novelty_group_id}|{item.complexity_group_id}": str(item.coefficient)
            for item in EngineeringComplexityCoefficient.objects.all()
        },
    }


def calculate_engineering_document_values(cleaned_data, monthly_coefficient):
    document_kind = cleaned_data["document_kind"]
    actual_format = cleaned_data["actual_format"]
    novelty_group = cleaned_data["novelty_group"]
    complexity_group = cleaned_data["complexity_group"]
    special_condition = cleaned_data["special_condition"]
    kl_quantity = cleaned_data.get("kl_quantity") or Decimal("0")
    collection_format = document_kind.collection_format.strip()

    format_coefficient = EngineeringFormatCoefficient.objects.filter(
        collection_format__iexact=collection_format,
        actual_format__iexact=actual_format.name,
    ).first()
    price = EngineeringDocumentKindPrice.objects.filter(document_kind=document_kind).first()
    complexity = EngineeringComplexityCoefficient.objects.filter(
        document_kind=document_kind,
        novelty_group=novelty_group,
        complexity_group=complexity_group,
    ).first()

    errors = []
    if not collection_format:
        errors.append(f"{document_kind}: не заполнен формат КД по сборнику.")
    if format_coefficient is None:
        errors.append(f"{document_kind}: не найден Кф для {collection_format} -> {actual_format}.")
    if price is None:
        errors.append(f"{document_kind}: не задана цена Кц.")
    if complexity is None:
        errors.append(f"{document_kind}: не найден Кт для выбранной новизны и сложности.")
    if errors:
        return None, errors

    total = (
        format_coefficient.coefficient
        * special_condition.weight
        * monthly_coefficient.stage_coefficient
        * monthly_coefficient.inflation_rate
        * price.price
        * complexity.coefficient
        * kl_quantity
    ).quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)

    return {
        "collection_format": collection_format,
        "format_coefficient": format_coefficient.coefficient,
        "special_condition_coefficient": special_condition.weight,
        "document_kind_price": price.price,
        "complexity_coefficient": complexity.coefficient,
        "calculated_total": total,
    }, []


def next_engineering_entry_identifier():
    return f"KD-{timezone.now():%Y%m%d%H%M%S%f}"


ENGINEERING_IMPORT_FIELD_ALIASES = {
    "drawing_name": {
        "наименование чертежа",
        "наименование",
        "drawing name",
        "drawing_name",
    },
    "drawing_designation": {
        "обозначение чертежа",
        "обозначение",
        "drawing designation",
        "drawing_designation",
    },
    "special_condition": {
        "особые условия",
        "особое условие",
        "special condition",
        "special_condition",
    },
    "document_kind": {
        "тип кд",
        "тип документации",
        "document kind",
        "document_kind",
    },
    "actual_format": {
        "фактический формат",
        "формат факт",
        "actual format",
        "actual_format",
    },
    "novelty_group": {
        "группа новизны",
        "новизна",
        "novelty group",
        "novelty_group",
    },
    "complexity_group": {
        "группа сложности",
        "сложность",
        "complexity group",
        "complexity_group",
    },
    "kl_quantity": {
        "количество кл",
        "количество кл.",
        "кл",
        "kl quantity",
        "kl_quantity",
    },
}


def normalize_import_header(value):
    return " ".join(str(value or "").strip().casefold().replace(".", "").split())


def engineering_import_header_map(headers):
    normalized_headers = {normalize_import_header(header): index for index, header in enumerate(headers)}
    field_map = {}
    for field_name, aliases in ENGINEERING_IMPORT_FIELD_ALIASES.items():
        for alias in aliases:
            header_index = normalized_headers.get(normalize_import_header(alias))
            if header_index is not None:
                field_map[field_name] = header_index
                break
    return field_map


def engineering_import_rows_from_table(table_rows):
    if not table_rows:
        return []
    header_row_index = None
    field_map = {}
    for index, raw_row in enumerate(table_rows[:10]):
        candidate_map = engineering_import_header_map(list(raw_row))
        if {"drawing_name", "drawing_designation"}.issubset(candidate_map) and len(candidate_map) >= 4:
            header_row_index = index
            field_map = candidate_map
            break
    if header_row_index is None:
        return []
    imported_rows = []
    for raw_row in table_rows[header_row_index + 1:]:
        row = {}
        for field_name, index in field_map.items():
            value = raw_row[index] if index < len(raw_row) else ""
            if value is None:
                value = ""
            row[field_name] = str(value).strip()
        if any(row.values()):
            imported_rows.append(row)
    return imported_rows


def read_engineering_import_file(uploaded_file):
    filename = uploaded_file.name.casefold()
    if filename.endswith(".csv"):
        raw_content = uploaded_file.read()
        try:
            text = raw_content.decode("utf-8-sig")
        except UnicodeDecodeError:
            text = raw_content.decode("cp1251")
        sample = text[:2048]
        try:
            dialect = csv.Sniffer().sniff(sample, delimiters=";,")
            table_rows = list(csv.reader(text.splitlines(), dialect))
        except csv.Error:
            table_rows = list(csv.reader(text.splitlines(), delimiter=";"))
        return engineering_import_rows_from_table(table_rows)
    if filename.endswith((".xlsx", ".xlsm")):
        workbook = load_workbook(BytesIO(uploaded_file.read()), read_only=True, data_only=True)
        worksheet = workbook.active
        return engineering_import_rows_from_table([list(row) for row in worksheet.iter_rows(values_only=True)])
    raise ValueError("Поддерживаются только файлы CSV, XLSX или XLSM.")


@login_required
def profile(request):
    employee = user_employee(request.user)
    site_access = request.user.site_access if hasattr(request.user, "site_access") else None
    repair_sites = site_access.repair_sites.all() if site_access else []
    runtime_count = RuntimeEntry.objects.filter(entered_by=request.user).count()
    latest_runtime_entries = RuntimeEntry.objects.filter(entered_by=request.user).select_related(
        "equipment", "location", "repair_site"
    )[:5]
    return render(
        request,
        "portal/profile.html",
        {
            "employee": employee,
            "repair_sites": repair_sites,
            "runtime_count": runtime_count,
            "latest_runtime_entries": latest_runtime_entries,
            "can_use_engineering_documents": has_engineering_document_access(request.user),
            "can_manage_engineering_coefficients": has_engineering_coefficients_access(request.user),
        },
    )


@login_required
def engineering_documents(request):
    if not has_engineering_document_access(request.user):
        raise PermissionDenied

    EntryFormSet = formset_factory(EngineeringDocumentEntryForm, extra=1)
    period_data = request.POST if request.method == "POST" else request.GET or None
    period_form = EngineeringPeriodForm(period_data)
    if period_form.is_valid():
        reporting_month = int(period_form.cleaned_data["reporting_month"])
        reporting_year = int(period_form.cleaned_data["reporting_year"])
    else:
        today = timezone.localdate()
        reporting_month = today.month
        reporting_year = today.year
        period_form = EngineeringPeriodForm(initial={"reporting_month": reporting_month, "reporting_year": reporting_year})
    monthly_coefficient = engineering_monthly_coefficient(reporting_year, reporting_month)
    formset = EntryFormSet(request.POST or None)
    recent_entries = EngineeringDocumentEntry.objects.filter(entered_by=request.user).select_related(
        "document_kind",
        "actual_format",
        "novelty_group",
        "complexity_group",
        "special_condition",
    )[:10]

    if request.method == "POST" and formset.is_valid():
        saved_count = 0
        if monthly_coefficient is None:
            messages.error(request, "Для выбранного периода не настроены коэффициент стадийности и коэффициент инфляции.")
            return redirect(f"{request.path}?reporting_month={reporting_month}&reporting_year={reporting_year}")
        for index, form in enumerate(formset, start=1):
            if not form.has_changed():
                continue

            calculated_values, calculation_errors = calculate_engineering_document_values(form.cleaned_data, monthly_coefficient)
            if calculation_errors:
                for error in calculation_errors:
                    messages.error(request, f"Строка {index}: {error}")
                continue

            entry = form.save(commit=False)
            entry.unique_identifier = f"{next_engineering_entry_identifier()}-{index}"
            entry.reporting_month = reporting_month
            entry.reporting_year = reporting_year
            entry.stage_coefficient = monthly_coefficient.stage_coefficient
            entry.monthly_coefficient = monthly_coefficient
            entry.inflation_rate = monthly_coefficient.inflation_rate
            for field, value in calculated_values.items():
                setattr(entry, field, value)
            entry.entered_by = request.user
            entry.save()
            saved_count += 1

        if saved_count:
            messages.success(request, f"Сохранено строк: {saved_count}.")
            return redirect("portal:engineering_documents")
        messages.info(request, "Заполните хотя бы одну строку.")

    return render(
        request,
        "portal/engineering_documents.html",
        {
            "period_form": period_form,
            "reporting_month": reporting_month,
            "reporting_year": reporting_year,
            "monthly_coefficient": monthly_coefficient,
            "monthly_coefficients": engineering_monthly_coefficients_payload(),
            "calculation_data": engineering_calculation_payload(),
            "formset": formset,
            "recent_entries": recent_entries,
        },
    )


@login_required
@require_POST
def engineering_documents_import(request):
    if not has_engineering_document_access(request.user):
        raise PermissionDenied
    uploaded_file = request.FILES.get("file")
    if uploaded_file is None:
        return JsonResponse({"error": "Файл не передан."}, status=400)
    try:
        imported_rows = read_engineering_import_file(uploaded_file)
    except Exception as exc:
        return JsonResponse({"error": str(exc)}, status=400)
    return JsonResponse({"rows": imported_rows})


@login_required
def engineering_coefficients(request):
    if not has_engineering_coefficients_access(request.user):
        raise PermissionDenied

    action = request.POST.get("action", "") if request.method == "POST" else ""
    active_tab = request.POST.get("active_tab") or request.GET.get("tab") or "period"
    form = EngineeringMonthlyCoefficientForm(request.POST if action == "period_coefficients" else None)
    performance_period_data = request.POST if action == "employee_coefficients" else request.GET or None
    performance_period_form = EngineeringPerformancePeriodForm(performance_period_data)
    if performance_period_form.is_valid():
        performance_month = int(performance_period_form.cleaned_data["performance_month"])
        performance_year = int(performance_period_form.cleaned_data["performance_year"])
    else:
        today = timezone.localdate()
        performance_month = today.month
        performance_year = today.year
        performance_period_form = EngineeringPerformancePeriodForm(
            initial={"performance_month": performance_month, "performance_year": performance_year}
        )

    if request.method == "POST" and action == "period_coefficients" and form.is_valid():
        reporting_month = int(form.cleaned_data["reporting_month"])
        reporting_year = int(form.cleaned_data["reporting_year"])
        coefficient, _ = EngineeringMonthlyCoefficient.objects.update_or_create(
            reporting_month=reporting_month,
            reporting_year=reporting_year,
            defaults={
                "stage_coefficient": form.cleaned_data["stage_coefficient"],
                "inflation_rate": form.cleaned_data["inflation_rate"],
                "comment": form.cleaned_data["comment"],
            },
        )
        messages.success(request, f"Коэффициенты на {coefficient.reporting_month:02d}.{coefficient.reporting_year} сохранены.")
        return redirect("portal:engineering_coefficients")

    performance_coefficients = list(EngineeringPerformanceCoefficient.objects.filter(is_active=True))
    employees = list(engineering_department_employees())

    if request.method == "POST" and action == "employee_coefficients" and performance_period_form.is_valid():
        saved_count = 0
        has_errors = False
        for employee in employees:
            employee_values = []
            for performance_coefficient in performance_coefficients:
                field_name = f"value-{employee.id}-{performance_coefficient.id}"
                try:
                    value = parse_decimal_value(request.POST.get(field_name, performance_coefficient.default_value))
                except InvalidOperation:
                    messages.error(
                        request,
                        f"{employee.full_name}, {performance_coefficient.code}: введите числовое значение.",
                    )
                    has_errors = True
                    continue
                employee_values.append(value)
                EngineeringEmployeePerformanceCoefficient.objects.update_or_create(
                    employee=employee,
                    coefficient=performance_coefficient,
                    reporting_month=performance_month,
                    reporting_year=performance_year,
                    defaults={"value": value},
                )
                saved_count += 1
            if employee_values:
                EngineeringEmployeePerformanceAverage.objects.update_or_create(
                    employee=employee,
                    reporting_month=performance_month,
                    reporting_year=performance_year,
                    defaults={"value": average_decimal(employee_values)},
                )
        if not has_errors:
            messages.success(
                request,
                f"Показатели эффективности на {performance_month:02d}.{performance_year} сохранены. Значений: {saved_count}.",
            )
            return redirect(f"{request.path}?tab=employees&performance_month={performance_month}&performance_year={performance_year}")
        active_tab = "employees"

    saved_values = {
        (item.employee_id, item.coefficient_id): item.value
        for item in EngineeringEmployeePerformanceCoefficient.objects.filter(
            employee__in=employees,
            coefficient__in=performance_coefficients,
            reporting_month=performance_month,
            reporting_year=performance_year,
        )
    }
    saved_averages = {
        item.employee_id: item.value
        for item in EngineeringEmployeePerformanceAverage.objects.filter(
            employee__in=employees,
            reporting_month=performance_month,
            reporting_year=performance_year,
        )
    }
    employee_rows = [
        {
            "employee": employee,
            "values": [
                {
                    "coefficient": performance_coefficient,
                    "input_name": f"value-{employee.id}-{performance_coefficient.id}",
                    "value": saved_values.get(
                        (employee.id, performance_coefficient.id),
                        performance_coefficient.default_value,
                    ),
                }
                for performance_coefficient in performance_coefficients
            ],
            "average": saved_averages.get(
                employee.id,
                average_decimal(
                    [
                        saved_values.get((employee.id, performance_coefficient.id), performance_coefficient.default_value)
                        for performance_coefficient in performance_coefficients
                    ]
                ),
            ),
        }
        for employee in employees
    ]

    coefficients = EngineeringMonthlyCoefficient.objects.all()[:12]
    return render(
        request,
        "portal/engineering_coefficients.html",
        {
            "form": form,
            "coefficients": coefficients,
            "active_tab": active_tab,
            "performance_period_form": performance_period_form,
            "performance_coefficients": performance_coefficients,
            "employee_rows": employee_rows,
        },
    )


def news_list(request):
    posts = NewsPost.objects.filter(is_published=True)
    return render(request, "portal/news_list.html", {"posts": posts})


def news_detail(request, slug):
    post = get_object_or_404(NewsPost, slug=slug, is_published=True)
    return render(request, "portal/news_detail.html", {"post": post})


def links(request):
    return render(request, "portal/links.html", {"links": UsefulLink.objects.filter(is_visible=True)})


def documents(request):
    query = request.GET.get("q", "").strip()
    docs = Document.objects.filter(is_public=True).select_related("category")
    if query:
        docs = docs.filter(
            Q(title__icontains=query)
            | Q(description__icontains=query)
            | Q(equipment_type__icontains=query)
            | Q(version__icontains=query)
        )
    return render(
        request,
        "portal/documents.html",
        {"documents": docs, "categories": DocumentCategory.objects.all(), "query": query},
    )


def directory(request):
    return redirect("portal:employee_directory")


def employee_directory(request):
    query = request.GET.get("q", "").strip()
    department_id = request.GET.get("department", "").strip()
    position = request.GET.get("position", "").strip()
    employees = Employee.objects.filter(is_visible=True).select_related("department")
    if query:
        employees = employees.filter(
            Q(full_name__icontains=query)
            | Q(position__icontains=query)
            | Q(email__icontains=query)
            | Q(phone__icontains=query)
            | Q(extension__icontains=query)
            | Q(department__title__icontains=query)
        )
    if department_id:
        employees = employees.filter(department_id=department_id)
    if position:
        employees = employees.filter(position=position)
    positions = Employee.objects.filter(is_visible=True).exclude(position="").order_by("position").values_list("position", flat=True).distinct()
    return render(
        request,
        "portal/directory.html",
        {
            "employees": employees,
            "departments": Department.objects.all(),
            "positions": positions,
            "query": query,
            "selected_department": department_id,
            "selected_position": position,
        },
    )


def contractor_directory(request):
    query = request.GET.get("q", "").strip()
    activity_area = request.GET.get("activity_area", "").strip()
    contacts = ContractorContact.objects.filter(is_active=True)
    if query:
        contacts = contacts.filter(
            Q(organization_name__icontains=query)
            | Q(manager_full_name__icontains=query)
            | Q(contact_phone__icontains=query)
            | Q(reception_email__icontains=query)
            | Q(director_email__icontains=query)
            | Q(activity_area__icontains=query)
            | Q(postal_address__icontains=query)
        )
    if activity_area:
        contacts = contacts.filter(activity_area=activity_area)
    activity_areas = ContractorContact.objects.filter(is_active=True).exclude(activity_area="").order_by("activity_area").values_list("activity_area", flat=True).distinct()
    return render(
        request,
        "portal/contractor_directory.html",
        {
            "contacts": contacts,
            "activity_areas": activity_areas,
            "query": query,
            "selected_activity_area": activity_area,
        },
    )


def gallery(request):
    albums = GalleryAlbum.objects.filter(is_visible=True).prefetch_related("images")
    return render(request, "portal/gallery.html", {"albums": albums})


def user_locations(user):
    locations = OperationLocation.objects.filter(is_active=True, repair_site__is_active=True)
    if user.is_superuser or user.is_staff:
        return locations.select_related("repair_site", "enterprise")

    site_ids = set()
    if hasattr(user, "site_access"):
        site_ids.update(user.site_access.repair_sites.values_list("id", flat=True))
    if hasattr(user, "employee_profile") and user.employee_profile.repair_site_id:
        site_ids.add(user.employee_profile.repair_site_id)

    return locations.filter(repair_site_id__in=site_ids).select_related("repair_site", "enterprise")


def parse_meter_value(raw_value):
    raw_value = raw_value.strip().replace(",", ".")
    if not raw_value:
        return None
    return Decimal(raw_value)


def runtime_rows(location, meter_date):
    equipment = Equipment.objects.filter(location=location, is_active=True).select_related("owner", "location")
    entries = RuntimeEntry.objects.filter(location=location, meter_date=meter_date)
    entries_by_equipment = {entry.equipment_id: entry for entry in entries}
    rows = []
    for item in equipment:
        entry = entries_by_equipment.get(item.id)
        rows.append(
            {
                "equipment": item,
                "entry": entry,
                "value": entry.meter_value if entry else "",
            }
        )
    return rows


def save_runtime_rows(request, location, meter_date, rows):
    saved_count = 0
    errors = []
    for row in rows:
        equipment = row["equipment"]
        raw_value = request.POST.get(f"meter_{equipment.id}", "")
        try:
            meter_value = parse_meter_value(raw_value)
        except (InvalidOperation, ValueError):
            errors.append(f"{equipment}: некорректное значение")
            continue

        if meter_value is None:
            continue

        entry, created = RuntimeEntry.objects.update_or_create(
            equipment=equipment,
            meter_date=meter_date,
            defaults={
                "repair_site": location.repair_site,
                "location": location,
                "meter_value": meter_value,
                "entered_by": row["entry"].entered_by if row["entry"] else request.user,
                "updated_by": request.user if row["entry"] else None,
            },
        )
        saved_count += 1

        if equipment.last_meter_date is None or meter_date >= equipment.last_meter_date:
            equipment.last_meter_value = meter_value
            equipment.last_meter_date = meter_date
            equipment.save(update_fields=["last_meter_value", "last_meter_date", "updated_at"])

    return saved_count, errors


def runtime_period_initial():
    today = timezone.localdate()
    return {"date_from": today.replace(day=1), "date_to": today}


def runtime_entries_for_user(user, date_from, date_to):
    return RuntimeEntry.objects.filter(
        location__in=user_locations(user),
        meter_date__range=(date_from, date_to),
    ).select_related("equipment", "equipment__owner", "location", "repair_site", "entered_by").order_by(
        "meter_date", "repair_site__title", "location__title", "equipment__title", "equipment__garage_number"
    )


@login_required
def runtime_dashboard(request):
    locations = user_locations(request.user)
    export_form = RuntimeExportForm(request.GET or None, initial=runtime_period_initial())
    journal_entries = RuntimeEntry.objects.none()
    if export_form.is_valid():
        journal_entries = runtime_entries_for_user(
            request.user,
            export_form.cleaned_data["date_from"],
            export_form.cleaned_data["date_to"],
        )
    return render(
        request,
        "portal/runtime_dashboard.html",
        {"locations": locations, "journal_entries": journal_entries, "export_form": export_form},
    )


@login_required
def runtime_export(request):
    export_form = RuntimeExportForm(request.GET)
    if not export_form.is_valid():
        messages.error(request, "Укажите корректный период экспорта.")
        return redirect("portal:runtime_dashboard")

    date_from = export_form.cleaned_data["date_from"]
    date_to = export_form.cleaned_data["date_to"]
    entries = runtime_entries_for_user(request.user, date_from, date_to)

    workbook = Workbook()
    worksheet = workbook.active
    worksheet.title = "Наработка"
    headers = [
        "Дата",
        "Ремонтный участок",
        "Локация эксплуатации",
        "Владелец оборудования",
        "Модель",
        "Заводской номер",
        "Гаражный номер",
        "Идентификатор техники",
        "Статус гарантии",
        "Наработка, м/ч",
        "Внес пользователь",
        "Дата и время внесения",
    ]
    worksheet.append(headers)

    for entry in entries.iterator():
        worksheet.append(
            [
                entry.meter_date,
                entry.repair_site.title,
                entry.location.title,
                entry.equipment.owner.title,
                entry.equipment.title,
                entry.equipment.factory_number,
                entry.equipment.garage_number,
                entry.equipment.equipment_identifier,
                entry.equipment.get_warranty_status_display(),
                float(entry.meter_value),
                entry.entered_by.get_full_name() or entry.entered_by.get_username(),
                timezone.localtime(entry.entered_at).replace(tzinfo=None),
            ]
        )

    header_fill = PatternFill("solid", fgColor="E67E22")
    for cell in worksheet[1]:
        cell.fill = header_fill
        cell.font = Font(bold=True, color="FFFFFF")
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    worksheet.freeze_panes = "A2"
    worksheet.auto_filter.ref = worksheet.dimensions
    worksheet.column_dimensions["A"].width = 13
    worksheet.column_dimensions["J"].width = 17
    worksheet.column_dimensions["L"].width = 21
    for column in range(2, 10):
        worksheet.column_dimensions[get_column_letter(column)].width = 24
    worksheet.column_dimensions["K"].width = 22
    for cell in worksheet["A"][1:]:
        cell.number_format = "dd.mm.yyyy"
    for cell in worksheet["J"][1:]:
        cell.number_format = "0.0"
    for cell in worksheet["L"][1:]:
        cell.number_format = "dd.mm.yyyy hh:mm"

    output = BytesIO()
    workbook.save(output)
    filename = f"runtime_{date_from.isoformat()}_{date_to.isoformat()}.xlsx"
    response = HttpResponse(
        output.getvalue(),
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
    response["Content-Disposition"] = f'attachment; filename="{filename}"'
    return response


@login_required
def runtime_create(request):
    return runtime_form(request, mode="create")


@login_required
def runtime_edit(request):
    return runtime_form(request, mode="edit")


def runtime_form(request, mode):
    locations = user_locations(request.user)
    if not locations.exists():
        messages.warning(request, "Для вашей учетной записи не настроен доступ к ремонтному участку.")
        return redirect("portal:runtime_dashboard")

    location_locked = bool(request.GET.get("location") or request.POST.get("location"))
    form_data = request.POST.copy() if request.method == "POST" else request.GET.copy()
    if form_data and form_data.get("location") and not form_data.get("meter_date"):
        form_data["meter_date"] = timezone.localdate().isoformat()
    if not form_data:
        form_data = None
    form = RuntimeSelectionForm(form_data, locations=locations, initial={"meter_date": timezone.localdate()})
    selected_location = None
    meter_date = timezone.localdate()
    rows = []

    if form.is_valid():
        selected_location = form.cleaned_data["location"]
        meter_date = form.cleaned_data["meter_date"]
        rows = runtime_rows(selected_location, meter_date)

        if request.method == "POST":
            saved_count, errors = save_runtime_rows(request, selected_location, meter_date, rows)
            for error in errors:
                messages.error(request, error)
            if saved_count:
                messages.success(request, f"Сохранено строк: {saved_count}.")
                return redirect(f"{request.path}?location={selected_location.id}&meter_date={meter_date.isoformat()}")
            if not errors:
                messages.info(request, "Заполните хотя бы одно значение наработки.")
    elif request.method == "GET" and locations.count() == 1:
        selected_location = locations.first()
        form = RuntimeSelectionForm(
            locations=locations,
            initial={"location": selected_location, "meter_date": meter_date},
        )
        rows = runtime_rows(selected_location, meter_date)

    template = "portal/runtime_form.html"
    return render(
        request,
        template,
        {
            "form": form,
            "mode": mode,
            "selected_location": selected_location,
            "location_locked": location_locked,
            "meter_date": meter_date,
            "rows": rows,
        },
    )
