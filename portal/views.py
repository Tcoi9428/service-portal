from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from decimal import Decimal, InvalidOperation

from .forms import RegistrationForm, RuntimeSelectionForm
from .models import (
    Department,
    Document,
    DocumentCategory,
    Employee,
    Equipment,
    GalleryAlbum,
    NewsPost,
    OperationLocation,
    RuntimeEntry,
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
    query = request.GET.get("q", "").strip()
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
    return render(request, "portal/directory.html", {"employees": employees, "departments": Department.objects.all(), "query": query})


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


@login_required
def runtime_dashboard(request):
    locations = user_locations(request.user)
    recent_entries = RuntimeEntry.objects.filter(location__in=locations).select_related(
        "equipment", "location", "repair_site", "entered_by"
    )[:10]
    return render(
        request,
        "portal/runtime_dashboard.html",
        {"locations": locations, "recent_entries": recent_entries},
    )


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
