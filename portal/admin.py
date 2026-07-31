from django.contrib import admin
from django.contrib.admin.sites import NotRegistered
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User

from .models import (
    CompanyActivityLocation,
    ContractorContact,
    Department,
    Document,
    DocumentCategory,
    Employee,
    EngineeringActualFormat,
    EngineeringComplexityGroup,
    EngineeringComplexityCoefficient,
    EngineeringDirection,
    EngineeringDocumentEntry,
    EngineeringDocumentKind,
    EngineeringDocumentKindPrice,
    EngineeringEmployeePerformanceAverage,
    EngineeringEmployeePerformanceCoefficient,
    EngineeringFormatCoefficient,
    EngineeringPageContent,
    EngineeringInflationRate,
    EngineeringMonthlyCoefficient,
    EngineeringNoveltyGroup,
    EngineeringPerformanceCoefficient,
    EngineeringSpecialCondition,
    Enterprise,
    Equipment,
    GalleryAlbum,
    GalleryImage,
    NewsCategory,
    NewsPost,
    OperationLocation,
    PortalSetting,
    RepairSite,
    RuntimeEntry,
    ServiceRequest,
    ServicePageContent,
    ServiceWork,
    UsefulLink,
    UserSiteAccess,
)


class UserSiteAccessInline(admin.StackedInline):
    model = UserSiteAccess
    can_delete = False
    extra = 0
    filter_horizontal = ("repair_sites",)


try:
    admin.site.unregister(User)
except NotRegistered:
    pass


@admin.register(User)
class PortalUserAdmin(UserAdmin):
    inlines = [UserSiteAccessInline]


@admin.register(PortalSetting)
class PortalSettingAdmin(admin.ModelAdmin):
    fieldsets = ((None, {"fields": ("company_name", "tagline", "phone", "email", "address")}),)


@admin.register(CompanyActivityLocation)
class CompanyActivityLocationAdmin(admin.ModelAdmin):
    fieldsets = (
        ("Описание", {"fields": ("city", "region", "equipment_count", "equipment_types", "is_active")}),
        ("Геопозиция", {"fields": ("latitude", "longitude")}),
        ("Отображение метки", {"fields": ("marker_color", "marker_icon", "label_position", "sort_order")}),
        ("Позиция на старой схеме", {"fields": ("map_x", "map_y"), "classes": ("collapse",)}),
    )
    list_display = (
        "city",
        "region",
        "equipment_count",
        "latitude",
        "longitude",
        "marker_color",
        "label_position",
        "sort_order",
        "is_active",
    )
    list_filter = ("is_active", "region")
    search_fields = ("city", "region", "equipment_types")
    list_editable = ("equipment_count", "marker_color", "label_position", "sort_order", "is_active")


@admin.register(EngineeringPageContent)
class EngineeringPageContentAdmin(admin.ModelAdmin):
    fieldsets = (
        ("Страница", {"fields": ("title", "eyebrow", "is_active")}),
        ("Первый блок", {"fields": ("intro_title", "intro_text", "intro_image")}),
        ("Направления", {"fields": ("directions_title",)}),
    )

    def has_add_permission(self, request):
        return not EngineeringPageContent.objects.exists()


@admin.register(EngineeringDirection)
class EngineeringDirectionAdmin(admin.ModelAdmin):
    list_display = ("title", "sort_order", "is_visible", "updated_at")
    list_editable = ("sort_order", "is_visible")
    search_fields = ("title", "description")
    list_filter = ("is_visible",)


class EngineeringReferenceAdmin(admin.ModelAdmin):
    list_display = ("name", "weight", "sort_order", "is_active", "updated_at")
    list_editable = ("weight", "sort_order", "is_active")
    list_filter = ("is_active",)
    search_fields = ("name", "description")


@admin.register(EngineeringDocumentKind)
class EngineeringDocumentKindAdmin(EngineeringReferenceAdmin):
    list_display = ("name", "weight", "collection_format", "sort_order", "is_active", "updated_at")
    list_editable = ("weight", "collection_format", "sort_order", "is_active")
    search_fields = ("name", "description", "collection_format")


@admin.register(EngineeringActualFormat)
class EngineeringActualFormatAdmin(EngineeringReferenceAdmin):
    pass


@admin.register(EngineeringNoveltyGroup)
class EngineeringNoveltyGroupAdmin(EngineeringReferenceAdmin):
    pass


@admin.register(EngineeringComplexityGroup)
class EngineeringComplexityGroupAdmin(EngineeringReferenceAdmin):
    pass


@admin.register(EngineeringSpecialCondition)
class EngineeringSpecialConditionAdmin(admin.ModelAdmin):
    list_display = ("name", "weight", "sort_order", "is_active", "updated_at")
    list_editable = ("weight", "sort_order", "is_active")
    list_filter = ("is_active",)
    search_fields = ("name",)


@admin.register(EngineeringFormatCoefficient)
class EngineeringFormatCoefficientAdmin(admin.ModelAdmin):
    list_display = ("collection_format", "actual_format", "coefficient", "updated_at")
    list_filter = ("collection_format", "actual_format")
    search_fields = ("collection_format", "actual_format")


@admin.register(EngineeringDocumentKindPrice)
class EngineeringDocumentKindPriceAdmin(admin.ModelAdmin):
    list_display = ("document_kind", "price", "updated_at")
    search_fields = ("document_kind__name",)


@admin.register(EngineeringComplexityCoefficient)
class EngineeringComplexityCoefficientAdmin(admin.ModelAdmin):
    list_display = ("document_kind", "novelty_group", "complexity_group", "coefficient", "updated_at")
    list_filter = ("document_kind", "novelty_group", "complexity_group")
    search_fields = ("document_kind__name", "novelty_group__name", "complexity_group__name")


@admin.register(EngineeringInflationRate)
class EngineeringInflationRateAdmin(admin.ModelAdmin):
    list_display = ("value", "start_date", "end_date", "is_active", "updated_at")
    list_editable = ("end_date", "is_active")
    list_filter = ("is_active", "start_date")
    date_hierarchy = "start_date"


@admin.register(EngineeringMonthlyCoefficient)
class EngineeringMonthlyCoefficientAdmin(admin.ModelAdmin):
    list_display = ("reporting_month", "reporting_year", "stage_coefficient", "inflation_rate", "updated_at")
    list_filter = ("reporting_year", "reporting_month", "stage_coefficient")
    search_fields = ("comment",)


@admin.register(EngineeringPerformanceCoefficient)
class EngineeringPerformanceCoefficientAdmin(admin.ModelAdmin):
    list_display = ("code", "default_value", "is_active", "updated_at")
    list_editable = ("default_value", "is_active")
    list_filter = ("is_active",)
    search_fields = ("code", "description")


@admin.register(EngineeringEmployeePerformanceCoefficient)
class EngineeringEmployeePerformanceCoefficientAdmin(admin.ModelAdmin):
    list_display = ("employee", "coefficient", "reporting_month", "reporting_year", "value", "updated_at")
    list_filter = ("reporting_year", "reporting_month", "coefficient")
    search_fields = ("employee__full_name", "coefficient__code", "coefficient__description")


@admin.register(EngineeringEmployeePerformanceAverage)
class EngineeringEmployeePerformanceAverageAdmin(admin.ModelAdmin):
    list_display = ("employee", "reporting_month", "reporting_year", "value", "updated_at")
    list_filter = ("reporting_year", "reporting_month")
    search_fields = ("employee__full_name",)
    readonly_fields = ("created_at", "updated_at")


@admin.register(EngineeringDocumentEntry)
class EngineeringDocumentEntryAdmin(admin.ModelAdmin):
    list_display = (
        "unique_identifier",
        "drawing_designation",
        "drawing_name",
        "reporting_month",
        "reporting_year",
        "inflation_rate",
        "calculated_total",
        "entered_by",
        "created_at",
    )
    list_filter = (
        "reporting_year",
        "reporting_month",
        "document_kind",
        "actual_format",
        "novelty_group",
        "complexity_group",
        "special_condition",
        "stage_coefficient",
        "kl_quantity",
        "entered_by",
    )
    search_fields = ("unique_identifier", "drawing_name", "drawing_designation", "entered_by__username")
    readonly_fields = (
        "collection_format",
        "format_coefficient",
        "special_condition_coefficient",
        "document_kind_price",
        "complexity_coefficient",
        "calculated_total",
        "created_at",
        "updated_at",
    )


@admin.register(ServicePageContent)
class ServicePageContentAdmin(admin.ModelAdmin):
    fieldsets = (
        ("Страница", {"fields": ("title", "eyebrow", "is_active")}),
        ("Первый блок", {"fields": ("intro_title", "intro_text", "intro_image")}),
        ("Разделы", {"fields": ("works_title", "map_title")}),
    )

    def has_add_permission(self, request):
        return not ServicePageContent.objects.exists()


@admin.register(ServiceWork)
class ServiceWorkAdmin(admin.ModelAdmin):
    list_display = ("title", "sort_order", "is_visible", "updated_at")
    list_editable = ("sort_order", "is_visible")
    search_fields = ("title", "description")
    list_filter = ("is_visible",)


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ("title", "sort_order", "updated_at")
    search_fields = ("title", "description")
    list_editable = ("sort_order",)


@admin.register(Enterprise)
class EnterpriseAdmin(admin.ModelAdmin):
    list_display = ("title", "short_title", "is_active", "updated_at")
    search_fields = ("title", "short_title")
    list_filter = ("is_active",)
    list_editable = ("is_active",)


@admin.register(RepairSite)
class RepairSiteAdmin(admin.ModelAdmin):
    list_display = ("title", "enterprise", "is_active", "updated_at")
    search_fields = ("title", "description", "enterprise__title")
    list_filter = ("enterprise", "is_active")
    list_editable = ("is_active",)


@admin.register(OperationLocation)
class OperationLocationAdmin(admin.ModelAdmin):
    list_display = ("title", "repair_site", "enterprise", "is_active", "updated_at")
    search_fields = ("title", "repair_site__title", "enterprise__title")
    list_filter = ("repair_site", "enterprise", "is_active")
    list_editable = ("is_active",)


@admin.register(UserSiteAccess)
class UserSiteAccessAdmin(admin.ModelAdmin):
    list_display = ("user",)
    search_fields = ("user__username", "user__first_name", "user__last_name")
    filter_horizontal = ("repair_sites",)


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ("full_name", "position", "department", "repair_site", "user", "phone", "extension", "is_visible")
    list_filter = ("department", "repair_site", "is_visible")
    search_fields = ("full_name", "position", "email", "phone", "extension", "office", "user__username")
    list_editable = ("is_visible",)


@admin.register(Equipment)
class EquipmentAdmin(admin.ModelAdmin):
    list_display = (
        "equipment_identifier",
        "title",
        "garage_number",
        "factory_number",
        "owner",
        "location",
        "warranty_status",
        "last_meter_value",
        "last_meter_date",
        "is_active",
    )
    list_filter = ("owner", "location__repair_site", "location", "warranty_status", "is_active")
    search_fields = ("equipment_identifier", "title", "garage_number", "factory_number", "owner__title", "location__title")
    list_editable = ("is_active",)


@admin.register(RuntimeEntry)
class RuntimeEntryAdmin(admin.ModelAdmin):
    list_display = ("equipment", "meter_value", "meter_date", "location", "repair_site", "entered_by", "entered_at")
    list_filter = ("meter_date", "repair_site", "location", "entered_by")
    search_fields = ("equipment__title", "equipment__garage_number", "equipment__factory_number", "entered_by__username")
    readonly_fields = ("created_at", "updated_at", "entered_at")
    date_hierarchy = "meter_date"


@admin.register(NewsCategory)
class NewsCategoryAdmin(admin.ModelAdmin):
    list_display = ("title", "slug")
    prepopulated_fields = {"slug": ("title",)}
    search_fields = ("title",)


@admin.register(NewsPost)
class NewsPostAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "published_at", "is_featured", "is_published")
    list_filter = ("category", "is_featured", "is_published", "published_at")
    search_fields = ("title", "summary", "body")
    prepopulated_fields = {"slug": ("title",)}
    list_editable = ("is_featured", "is_published")
    date_hierarchy = "published_at"


@admin.register(UsefulLink)
class UsefulLinkAdmin(admin.ModelAdmin):
    list_display = ("title", "url", "sort_order", "is_visible")
    search_fields = ("title", "description", "url")
    list_editable = ("sort_order", "is_visible")


@admin.register(DocumentCategory)
class DocumentCategoryAdmin(admin.ModelAdmin):
    list_display = ("title", "sort_order")
    search_fields = ("title", "description")
    list_editable = ("sort_order",)


@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "equipment_type", "version", "is_public", "updated_at")
    list_filter = ("category", "is_public", "equipment_type")
    search_fields = ("title", "description", "equipment_type", "version")
    list_editable = ("is_public",)


class GalleryImageInline(admin.TabularInline):
    model = GalleryImage
    extra = 1


@admin.register(GalleryAlbum)
class GalleryAlbumAdmin(admin.ModelAdmin):
    list_display = ("title", "is_visible", "created_at")
    search_fields = ("title", "description")
    list_editable = ("is_visible",)
    inlines = [GalleryImageInline]


@admin.register(ContractorContact)
class ContractorContactAdmin(admin.ModelAdmin):
    list_display = ("organization_name", "activity_area", "manager_full_name", "contact_phone", "is_active", "sort_order")
    list_filter = ("is_active", "activity_area")
    search_fields = (
        "organization_name",
        "manager_full_name",
        "contact_phone",
        "reception_email",
        "director_email",
        "activity_area",
        "postal_address",
    )
    list_editable = ("is_active", "sort_order")


@admin.register(ServiceRequest)
class ServiceRequestAdmin(admin.ModelAdmin):
    list_display = ("contact_name", "company", "equipment", "phone", "status", "created_at")
    list_filter = ("status", "created_at")
    search_fields = ("contact_name", "company", "phone", "email", "equipment", "message")
    list_editable = ("status",)
    readonly_fields = ("created_at", "updated_at")
