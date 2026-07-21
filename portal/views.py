from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from decimal import Decimal, InvalidOperation
from io import BytesIO
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from .forms import RegistrationForm, RuntimeExportForm, RuntimeSelectionForm
from .models import (
    CompanyActivityLocation,
    ContractorContact,
    Department,
    Document,
    DocumentCategory,
    Employee,
    EngineeringDirection,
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
