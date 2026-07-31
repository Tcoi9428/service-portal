from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils import timezone


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField("создано", auto_now_add=True)
    updated_at = models.DateTimeField("обновлено", auto_now=True)

    class Meta:
        abstract = True


class PortalSetting(models.Model):
    company_name = models.CharField("название компании", max_length=180, default="Сервис-Инжиниринг")
    tagline = models.CharField("слоган", max_length=240, default="Проектирование, сервис и ремонт шахтной спецтехники")
    phone = models.CharField("телефон", max_length=80, blank=True)
    email = models.EmailField("email", blank=True)
    address = models.CharField("адрес", max_length=240, blank=True)

    class Meta:
        verbose_name = "настройки портала"
        verbose_name_plural = "настройки портала"

    def __str__(self):
        return self.company_name


class CompanyActivityLocation(TimeStampedModel):
    LABEL_POSITION_CHOICES = [
        ("right", "справа"),
        ("left", "слева"),
        ("top", "сверху"),
        ("bottom", "снизу"),
    ]

    city = models.CharField("город / локация", max_length=120)
    region = models.CharField("регион", max_length=160, blank=True)
    equipment_count = models.PositiveIntegerField("количество техники", default=0)
    equipment_types = models.CharField("виды обслуживаемой техники", max_length=260)
    latitude = models.DecimalField("широта", max_digits=9, decimal_places=6, default=56.838011)
    longitude = models.DecimalField("долгота", max_digits=9, decimal_places=6, default=60.597465)
    marker_color = models.CharField("цвет метки", max_length=20, default="#f97316")
    marker_icon = models.CharField("иконка метки", max_length=20, default="service")
    label_position = models.CharField("положение карточки", max_length=10, choices=LABEL_POSITION_CHOICES, default="right")
    map_x = models.DecimalField("позиция X на карте, %", max_digits=5, decimal_places=2)
    map_y = models.DecimalField("позиция Y на карте, %", max_digits=5, decimal_places=2)
    sort_order = models.PositiveIntegerField("порядок", default=100)
    is_active = models.BooleanField("показывать", default=True)

    class Meta:
        ordering = ["sort_order", "city"]
        verbose_name = "точка деятельности"
        verbose_name_plural = "карта деятельности"

    def __str__(self):
        return self.city


class ServicePageContent(TimeStampedModel):
    title = models.CharField("заголовок страницы", max_length=180, default="Сервис спецтехники")
    eyebrow = models.CharField("надзаголовок", max_length=120, default="Сервис спецтехники")
    intro_title = models.CharField("заголовок первого блока", max_length=220, default="Комплексная поддержка парка горно-шахтной техники")
    intro_text = models.TextField(
        "текст первого блока",
        default=(
            "Компания сопровождает жизненный цикл оборудования: от анализа технического состояния "
            "до сервисного обслуживания, ремонта узлов и контроля наработки машин."
        ),
    )
    intro_image = models.FileField("изображение первого блока", upload_to="service/", blank=True)
    works_title = models.CharField("заголовок блока работ", max_length=180, default="Выполняемые работы")
    map_title = models.CharField("заголовок блока карты", max_length=180, default="Площадки обслуживания")
    is_active = models.BooleanField("использовать настройки", default=True)

    class Meta:
        verbose_name = "страница сервиса"
        verbose_name_plural = "страница сервиса"

    def __str__(self):
        return self.title


class ServiceWork(TimeStampedModel):
    title = models.CharField("заголовок", max_length=180)
    description = models.TextField("описание")
    image = models.FileField("изображение", upload_to="service/works/", blank=True)
    sort_order = models.PositiveIntegerField("порядок", default=100)
    is_visible = models.BooleanField("показывать", default=True)

    class Meta:
        ordering = ["sort_order", "title"]
        verbose_name = "выполняемая работа"
        verbose_name_plural = "выполняемые работы"

    def __str__(self):
        return self.title


class EngineeringPageContent(TimeStampedModel):
    title = models.CharField("заголовок страницы", max_length=180, default="Инжиниринг спецтехники")
    eyebrow = models.CharField("надзаголовок", max_length=120, default="Инжиниринг спецтехники")
    intro_title = models.CharField("заголовок первого блока", max_length=220, default="Проектирование и разработка шахтной спецтехники")
    intro_text = models.TextField(
        "текст первого блока",
        default=(
            "Инженерная команда разрабатывает технические решения для горно-шахтной техники: "
            "от компоновки и расчетов до конструкторской документации, опытных образцов и сопровождения внедрения."
        ),
    )
    intro_image = models.FileField("изображение первого блока", upload_to="engineering/", blank=True)
    directions_title = models.CharField("заголовок блока направлений", max_length=180, default="Наши направления")
    is_active = models.BooleanField("использовать настройки", default=True)

    class Meta:
        verbose_name = "страница инжиниринга"
        verbose_name_plural = "страница инжиниринга"

    def __str__(self):
        return self.title


class EngineeringDirection(TimeStampedModel):
    title = models.CharField("заголовок", max_length=180)
    description = models.TextField("описание")
    image = models.FileField("изображение", upload_to="engineering/directions/", blank=True)
    sort_order = models.PositiveIntegerField("порядок", default=100)
    is_visible = models.BooleanField("показывать", default=True)

    class Meta:
        ordering = ["sort_order", "title"]
        verbose_name = "направление инжиниринга"
        verbose_name_plural = "направления инжиниринга"

    def __str__(self):
        return self.title


class EngineeringWeightedReference(TimeStampedModel):
    name = models.CharField("наименование", max_length=180)
    weight = models.DecimalField("вес", max_digits=10, decimal_places=3, default=1)
    description = models.TextField("описание", blank=True)
    sort_order = models.PositiveIntegerField("порядок", default=100)
    is_active = models.BooleanField("активно", default=True)

    class Meta:
        abstract = True
        ordering = ["sort_order", "name"]

    def __str__(self):
        return self.name


class EngineeringDocumentKind(EngineeringWeightedReference):
    collection_format = models.CharField("формат КД по сборнику", max_length=120, blank=True)

    class Meta(EngineeringWeightedReference.Meta):
        verbose_name = "тип КД"
        verbose_name_plural = "инжиниринг: типы КД"


class EngineeringActualFormat(EngineeringWeightedReference):
    class Meta(EngineeringWeightedReference.Meta):
        verbose_name = "фактический формат"
        verbose_name_plural = "инжиниринг: фактические форматы"


class EngineeringNoveltyGroup(EngineeringWeightedReference):
    class Meta(EngineeringWeightedReference.Meta):
        verbose_name = "группа новизны"
        verbose_name_plural = "инжиниринг: группы новизны"


class EngineeringComplexityGroup(EngineeringWeightedReference):
    class Meta(EngineeringWeightedReference.Meta):
        verbose_name = "группа сложности"
        verbose_name_plural = "инжиниринг: группы сложности"


class EngineeringSpecialCondition(TimeStampedModel):
    name = models.CharField("наименование", max_length=180)
    weight = models.DecimalField("вес", max_digits=10, decimal_places=3, default=1)
    sort_order = models.PositiveIntegerField("порядок", default=100)
    is_active = models.BooleanField("активно", default=True)

    class Meta:
        ordering = ["sort_order", "name"]
        verbose_name = "особое условие"
        verbose_name_plural = "инжиниринг: особые условия"

    def __str__(self):
        return self.name


class EngineeringFormatCoefficient(TimeStampedModel):
    collection_format = models.CharField("формат КД по сборнику", max_length=120)
    actual_format = models.CharField("фактический формат", max_length=120)
    coefficient = models.DecimalField("коэффициент Кф", max_digits=10, decimal_places=4)

    class Meta:
        ordering = ["collection_format", "actual_format"]
        unique_together = ("collection_format", "actual_format")
        verbose_name = "коэффициент формата"
        verbose_name_plural = "инжиниринг: коэффициенты форматов"

    def __str__(self):
        return f"{self.collection_format} -> {self.actual_format}: {self.coefficient}"


class EngineeringDocumentKindPrice(TimeStampedModel):
    document_kind = models.OneToOneField(
        EngineeringDocumentKind,
        verbose_name="тип КД",
        related_name="price_setting",
        on_delete=models.CASCADE,
    )
    price = models.DecimalField("цена Кц", max_digits=12, decimal_places=4)

    class Meta:
        ordering = ["document_kind__name"]
        verbose_name = "цена типа КД"
        verbose_name_plural = "инжиниринг: цены типов КД"

    def __str__(self):
        return f"{self.document_kind}: {self.price}"


class EngineeringComplexityCoefficient(TimeStampedModel):
    document_kind = models.ForeignKey(
        EngineeringDocumentKind,
        verbose_name="тип КД",
        related_name="complexity_coefficients",
        on_delete=models.CASCADE,
    )
    novelty_group = models.ForeignKey(
        EngineeringNoveltyGroup,
        verbose_name="группа новизны",
        related_name="complexity_coefficients",
        on_delete=models.CASCADE,
    )
    complexity_group = models.ForeignKey(
        EngineeringComplexityGroup,
        verbose_name="группа сложности",
        related_name="complexity_coefficients",
        on_delete=models.CASCADE,
    )
    coefficient = models.DecimalField("коэффициент Кт", max_digits=10, decimal_places=4)

    class Meta:
        ordering = ["document_kind__name", "novelty_group__name", "complexity_group__name"]
        unique_together = ("document_kind", "novelty_group", "complexity_group")
        verbose_name = "коэффициент сложности"
        verbose_name_plural = "инжиниринг: коэффициенты сложности"

    def __str__(self):
        return f"{self.document_kind} / {self.novelty_group} / {self.complexity_group}: {self.coefficient}"


class EngineeringInflationRate(TimeStampedModel):
    start_date = models.DateField("дата начала действия")
    end_date = models.DateField("дата конца действия", null=True, blank=True)
    value = models.DecimalField("значение", max_digits=10, decimal_places=4)
    is_active = models.BooleanField("активно", default=True)

    class Meta:
        ordering = ["-start_date"]
        verbose_name = "коэффициент инфляции"
        verbose_name_plural = "инжиниринг: коэффициенты инфляции"

    def __str__(self):
        period_end = self.end_date.strftime("%d.%m.%Y") if self.end_date else "без окончания"
        return f"{self.value} ({self.start_date:%d.%m.%Y} - {period_end})"


class EngineeringMonthlyCoefficient(TimeStampedModel):
    reporting_month = models.PositiveSmallIntegerField("отчетный месяц")
    reporting_year = models.PositiveSmallIntegerField("отчетный год")
    stage_coefficient = models.DecimalField("коэффициент стадийности", max_digits=10, decimal_places=4)
    inflation_rate = models.DecimalField("коэффициент инфляции", max_digits=10, decimal_places=4)
    comment = models.CharField("комментарий", max_length=240, blank=True)

    class Meta:
        ordering = ["-reporting_year", "-reporting_month"]
        unique_together = ("reporting_month", "reporting_year")
        verbose_name = "помесячный коэффициент ИКО"
        verbose_name_plural = "инжиниринг: помесячные коэффициенты"

    def __str__(self):
        return f"{self.reporting_month:02d}.{self.reporting_year}: {self.stage_coefficient} / {self.inflation_rate}"


class EngineeringPerformanceCoefficient(TimeStampedModel):
    code = models.CharField("обозначение коэффициента", max_length=40, unique=True)
    description = models.TextField("описание коэффициента", blank=True)
    default_value = models.DecimalField("значение по умолчанию", max_digits=10, decimal_places=4, default=1)
    is_active = models.BooleanField("активный", default=True)

    class Meta:
        ordering = ["code"]
        verbose_name = "коэффициент эффективности ИКО"
        verbose_name_plural = "инжиниринг: коэффициенты эффективности"

    def __str__(self):
        return self.code


class EngineeringEmployeePerformanceCoefficient(TimeStampedModel):
    employee = models.ForeignKey(
        "Employee",
        verbose_name="сотрудник",
        related_name="engineering_performance_values",
        on_delete=models.CASCADE,
    )
    coefficient = models.ForeignKey(
        EngineeringPerformanceCoefficient,
        verbose_name="коэффициент",
        related_name="employee_values",
        on_delete=models.CASCADE,
    )
    reporting_month = models.PositiveSmallIntegerField("отчетный месяц")
    reporting_year = models.PositiveSmallIntegerField("отчетный год")
    value = models.DecimalField("значение", max_digits=10, decimal_places=4)

    class Meta:
        ordering = ["-reporting_year", "-reporting_month", "employee__full_name", "coefficient__code"]
        unique_together = ("employee", "coefficient", "reporting_month", "reporting_year")
        verbose_name = "значение коэффициента эффективности ИКО"
        verbose_name_plural = "инжиниринг: значения коэффициентов эффективности"

    def __str__(self):
        return f"{self.employee} · {self.coefficient} · {self.reporting_month:02d}.{self.reporting_year}: {self.value}"


class EngineeringEmployeePerformanceAverage(TimeStampedModel):
    employee = models.ForeignKey(
        "Employee",
        verbose_name="сотрудник",
        related_name="engineering_performance_averages",
        on_delete=models.CASCADE,
    )
    reporting_month = models.PositiveSmallIntegerField("отчетный месяц")
    reporting_year = models.PositiveSmallIntegerField("отчетный год")
    value = models.DecimalField("средний коэффициент", max_digits=10, decimal_places=4)

    class Meta:
        ordering = ["-reporting_year", "-reporting_month", "employee__full_name"]
        unique_together = ("employee", "reporting_month", "reporting_year")
        verbose_name = "средний коэффициент эффективности ИКО"
        verbose_name_plural = "инжиниринг: средние коэффициенты эффективности"

    def __str__(self):
        return f"{self.employee} · {self.reporting_month:02d}.{self.reporting_year}: {self.value}"


class EngineeringDocumentEntry(TimeStampedModel):
    unique_identifier = models.CharField("уникальный идентификатор записи", max_length=120, unique=True)
    document_kind = models.ForeignKey(
        EngineeringDocumentKind,
        verbose_name="тип КД",
        related_name="document_entries",
        on_delete=models.PROTECT,
    )
    actual_format = models.ForeignKey(
        EngineeringActualFormat,
        verbose_name="фактический формат",
        related_name="document_entries",
        on_delete=models.PROTECT,
    )
    novelty_group = models.ForeignKey(
        EngineeringNoveltyGroup,
        verbose_name="группа новизны",
        related_name="document_entries",
        on_delete=models.PROTECT,
    )
    complexity_group = models.ForeignKey(
        EngineeringComplexityGroup,
        verbose_name="группа сложности",
        related_name="document_entries",
        on_delete=models.PROTECT,
    )
    special_condition = models.ForeignKey(
        EngineeringSpecialCondition,
        verbose_name="особые условия",
        related_name="document_entries",
        on_delete=models.PROTECT,
    )
    stage_coefficient = models.DecimalField("коэффициент стадийности", max_digits=10, decimal_places=4, null=True, blank=True)
    collection_format = models.CharField("формат КД по сборнику", max_length=120, blank=True)
    format_coefficient = models.DecimalField("Кф", max_digits=10, decimal_places=4, null=True, blank=True)
    special_condition_coefficient = models.DecimalField("Ку", max_digits=10, decimal_places=4, null=True, blank=True)
    document_kind_price = models.DecimalField("Кц", max_digits=12, decimal_places=4, null=True, blank=True)
    complexity_coefficient = models.DecimalField("Кт", max_digits=10, decimal_places=4, null=True, blank=True)
    kl_quantity = models.DecimalField("количество Кл.", max_digits=10, decimal_places=3, null=True, blank=True)
    inflation_rate_record = models.ForeignKey(
        EngineeringInflationRate,
        verbose_name="период коэффициента инфляции",
        related_name="document_entries",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
    )
    monthly_coefficient = models.ForeignKey(
        EngineeringMonthlyCoefficient,
        verbose_name="помесячная настройка коэффициентов",
        related_name="document_entries",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
    )
    inflation_rate = models.DecimalField("коэффициент инфляции", max_digits=10, decimal_places=4)
    drawing_name = models.CharField("наименование чертежа", max_length=240)
    reporting_month = models.PositiveSmallIntegerField("отчетный месяц")
    reporting_year = models.PositiveSmallIntegerField("отчетный год")
    drawing_designation = models.CharField("обозначение чертежа", max_length=180)
    calculated_total = models.DecimalField("итоговая сумма", max_digits=18, decimal_places=4, null=True, blank=True)
    entered_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name="внес пользователь",
        related_name="engineering_document_entries",
        on_delete=models.PROTECT,
    )

    class Meta:
        ordering = ["-reporting_year", "-reporting_month", "drawing_designation"]
        verbose_name = "строка журнала КД"
        verbose_name_plural = "инжиниринг: журнал КД"

    def __str__(self):
        return f"{self.unique_identifier} · {self.drawing_designation}"


class Department(TimeStampedModel):
    title = models.CharField("подразделение", max_length=160)
    description = models.TextField("описание", blank=True)
    sort_order = models.PositiveIntegerField("порядок", default=100)

    class Meta:
        ordering = ["sort_order", "title"]
        verbose_name = "подразделение"
        verbose_name_plural = "подразделения"

    def __str__(self):
        return self.title


class Enterprise(TimeStampedModel):
    title = models.CharField("предприятие собственник", max_length=180, unique=True)
    short_title = models.CharField("краткое название", max_length=80, blank=True)
    is_active = models.BooleanField("активно", default=True)

    class Meta:
        ordering = ["title"]
        verbose_name = "предприятие"
        verbose_name_plural = "предприятия"

    def __str__(self):
        return self.short_title or self.title


class RepairSite(TimeStampedModel):
    title = models.CharField("ремонтный участок", max_length=180, unique=True)
    enterprise = models.ForeignKey(
        Enterprise,
        verbose_name="предприятие",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="repair_sites",
    )
    description = models.TextField("описание", blank=True)
    is_active = models.BooleanField("активен", default=True)

    class Meta:
        ordering = ["title"]
        verbose_name = "ремонтный участок"
        verbose_name_plural = "ремонтные участки"

    def __str__(self):
        return self.title


class OperationLocation(TimeStampedModel):
    title = models.CharField("локация эксплуатации", max_length=180)
    repair_site = models.ForeignKey(
        RepairSite,
        verbose_name="ремонтный участок",
        related_name="locations",
        on_delete=models.CASCADE,
    )
    enterprise = models.ForeignKey(
        Enterprise,
        verbose_name="предприятие",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="operation_locations",
    )
    is_active = models.BooleanField("активна", default=True)

    class Meta:
        ordering = ["repair_site__title", "title"]
        unique_together = ("repair_site", "enterprise", "title")
        verbose_name = "локация эксплуатации"
        verbose_name_plural = "локации эксплуатации"

    def __str__(self):
        return f"{self.repair_site} · {self.title}"


class UserSiteAccess(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        verbose_name="пользователь",
        related_name="site_access",
        on_delete=models.CASCADE,
    )
    repair_sites = models.ManyToManyField(RepairSite, verbose_name="доступные участки", blank=True)

    class Meta:
        verbose_name = "доступ пользователя к участкам"
        verbose_name_plural = "доступы пользователей к участкам"

    def __str__(self):
        return self.user.get_username()


class Employee(TimeStampedModel):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        verbose_name="учетная запись",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="employee_profile",
    )
    department = models.ForeignKey(Department, verbose_name="подразделение", on_delete=models.SET_NULL, null=True, blank=True)
    repair_site = models.ForeignKey(
        RepairSite,
        verbose_name="ремонтный участок",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="employees",
    )
    full_name = models.CharField("ФИО", max_length=180)
    position = models.CharField("должность", max_length=180)
    email = models.EmailField("email", blank=True)
    phone = models.CharField("телефон", max_length=80, blank=True)
    extension = models.CharField("внутренний номер", max_length=30, blank=True)
    office = models.CharField("кабинет/участок", max_length=120, blank=True)
    photo = models.FileField("фото", upload_to="employees/", blank=True)
    is_visible = models.BooleanField("показывать", default=True)

    class Meta:
        ordering = ["full_name"]
        verbose_name = "сотрудник"
        verbose_name_plural = "сотрудники"

    def __str__(self):
        return self.full_name


class Equipment(TimeStampedModel):
    WARRANTY_YES = "warranty"
    WARRANTY_NO = "no_warranty"
    WARRANTY_CHOICES = [
        (WARRANTY_YES, "гарантия"),
        (WARRANTY_NO, "не гарантия"),
    ]

    title = models.CharField("наименование техники", max_length=180)
    equipment_identifier = models.CharField("идентификатор техники", max_length=320, blank=True, db_index=True)
    owner = models.ForeignKey(
        Enterprise,
        verbose_name="предприятие собственник",
        related_name="equipment",
        on_delete=models.PROTECT,
    )
    location = models.ForeignKey(
        OperationLocation,
        verbose_name="локация эксплуатации",
        related_name="equipment",
        on_delete=models.PROTECT,
    )
    factory_number = models.CharField("заводской номер", max_length=120, blank=True)
    garage_number = models.CharField("гаражный номер", max_length=120, blank=True)
    warranty_status = models.CharField("статус гарантии", max_length=20, choices=WARRANTY_CHOICES, default=WARRANTY_NO)
    last_meter_value = models.DecimalField("последнее значение наработки м/ч", max_digits=12, decimal_places=1, null=True, blank=True)
    last_meter_date = models.DateField("дата обновления наработки", null=True, blank=True)
    is_active = models.BooleanField("в эксплуатации", default=True)

    class Meta:
        ordering = ["location__title", "garage_number", "title"]
        verbose_name = "техника"
        verbose_name_plural = "справочник техники"

    def __str__(self):
        if self.equipment_identifier:
            return self.equipment_identifier
        number = self.garage_number or self.factory_number
        return f"{self.title} ({number})" if number else self.title


class RuntimeEntry(TimeStampedModel):
    equipment = models.ForeignKey(
        Equipment,
        verbose_name="техника",
        related_name="runtime_entries",
        on_delete=models.PROTECT,
    )
    repair_site = models.ForeignKey(
        RepairSite,
        verbose_name="ремонтный участок",
        related_name="runtime_entries",
        on_delete=models.PROTECT,
    )
    location = models.ForeignKey(
        OperationLocation,
        verbose_name="локация эксплуатации",
        related_name="runtime_entries",
        on_delete=models.PROTECT,
    )
    meter_date = models.DateField("дата наработки")
    meter_value = models.DecimalField("наработка м/ч", max_digits=12, decimal_places=1)
    entered_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name="внес пользователь",
        related_name="runtime_entries_created",
        on_delete=models.PROTECT,
    )
    entered_at = models.DateTimeField("дата и время внесения", default=timezone.now)
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name="изменил пользователь",
        related_name="runtime_entries_updated",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    comment = models.CharField("комментарий", max_length=240, blank=True)

    class Meta:
        ordering = ["-meter_date", "location__title", "equipment__garage_number"]
        unique_together = ("equipment", "meter_date")
        verbose_name = "наработка оборудования"
        verbose_name_plural = "наработка оборудования"

    def __str__(self):
        return f"{self.equipment} · {self.meter_date}: {self.meter_value} м/ч"


class NewsCategory(TimeStampedModel):
    title = models.CharField("категория", max_length=120)
    slug = models.SlugField("slug", unique=True)

    class Meta:
        ordering = ["title"]
        verbose_name = "категория новости"
        verbose_name_plural = "категории новостей"

    def __str__(self):
        return self.title


class NewsPost(TimeStampedModel):
    category = models.ForeignKey(NewsCategory, verbose_name="категория", on_delete=models.SET_NULL, null=True, blank=True)
    title = models.CharField("заголовок", max_length=220)
    slug = models.SlugField("slug", unique=True)
    summary = models.TextField("краткое описание", max_length=500)
    body = models.TextField("текст")
    cover = models.FileField("обложка", upload_to="news/", blank=True)
    published_at = models.DateTimeField("дата публикации", default=timezone.now)
    is_published = models.BooleanField("опубликовано", default=True)
    is_featured = models.BooleanField("важная новость", default=False)

    class Meta:
        ordering = ["-published_at"]
        verbose_name = "новость"
        verbose_name_plural = "новости"

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("portal:news_detail", kwargs={"slug": self.slug})


class UsefulLink(TimeStampedModel):
    title = models.CharField("название", max_length=180)
    url = models.URLField("ссылка")
    description = models.CharField("описание", max_length=260, blank=True)
    icon = models.CharField("иконка/код", max_length=40, blank=True)
    sort_order = models.PositiveIntegerField("порядок", default=100)
    is_visible = models.BooleanField("показывать", default=True)

    class Meta:
        ordering = ["sort_order", "title"]
        verbose_name = "полезная ссылка"
        verbose_name_plural = "полезные ссылки"

    def __str__(self):
        return self.title


class DocumentCategory(TimeStampedModel):
    title = models.CharField("категория", max_length=140)
    description = models.TextField("описание", blank=True)
    sort_order = models.PositiveIntegerField("порядок", default=100)

    class Meta:
        ordering = ["sort_order", "title"]
        verbose_name = "категория документов"
        verbose_name_plural = "категории документов"

    def __str__(self):
        return self.title


class Document(TimeStampedModel):
    category = models.ForeignKey(DocumentCategory, verbose_name="категория", on_delete=models.SET_NULL, null=True, blank=True)
    title = models.CharField("название", max_length=220)
    description = models.TextField("описание", blank=True)
    file = models.FileField("файл", upload_to="documents/")
    version = models.CharField("версия", max_length=40, blank=True)
    equipment_type = models.CharField("тип техники", max_length=160, blank=True)
    is_public = models.BooleanField("показывать", default=True)

    class Meta:
        ordering = ["category__sort_order", "title"]
        verbose_name = "документ"
        verbose_name_plural = "документы"

    def __str__(self):
        return self.title


class GalleryAlbum(TimeStampedModel):
    title = models.CharField("альбом", max_length=180)
    description = models.TextField("описание", blank=True)
    cover = models.FileField("обложка", upload_to="gallery/covers/", blank=True)
    is_visible = models.BooleanField("показывать", default=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "альбом"
        verbose_name_plural = "фотогалерея"

    def __str__(self):
        return self.title


class GalleryImage(TimeStampedModel):
    album = models.ForeignKey(GalleryAlbum, verbose_name="альбом", related_name="images", on_delete=models.CASCADE)
    image = models.FileField("изображение", upload_to="gallery/")
    caption = models.CharField("подпись", max_length=220, blank=True)
    sort_order = models.PositiveIntegerField("порядок", default=100)

    class Meta:
        ordering = ["sort_order", "created_at"]
        verbose_name = "фото"
        verbose_name_plural = "фото"

    def __str__(self):
        return self.caption or f"Фото {self.pk}"


class ContractorContact(TimeStampedModel):
    organization_name = models.CharField("наименование организации", max_length=220)
    contact_phone = models.CharField("контактный номер", max_length=80, blank=True)
    manager_full_name = models.CharField("руководитель организации", max_length=180, blank=True)
    reception_email = models.EmailField("почтовый адрес приемной", blank=True)
    director_email = models.EmailField("почтовый адрес директора", blank=True)
    activity_area = models.CharField("направление деятельности", max_length=220)
    postal_address = models.CharField("почтовый адрес", max_length=260, blank=True)
    comment = models.TextField("комментарий", blank=True)
    sort_order = models.PositiveIntegerField("порядок", default=100)
    is_active = models.BooleanField("показывать", default=True)

    class Meta:
        ordering = ["sort_order", "organization_name"]
        verbose_name = "контакт контрагента"
        verbose_name_plural = "контакты контрагентов"

    def __str__(self):
        return self.organization_name


class ServiceRequest(TimeStampedModel):
    STATUS_NEW = "new"
    STATUS_IN_PROGRESS = "in_progress"
    STATUS_DONE = "done"
    STATUS_CHOICES = [
        (STATUS_NEW, "новая"),
        (STATUS_IN_PROGRESS, "в работе"),
        (STATUS_DONE, "закрыта"),
    ]

    contact_name = models.CharField("контактное лицо", max_length=180)
    company = models.CharField("организация", max_length=180, blank=True)
    phone = models.CharField("телефон", max_length=80)
    email = models.EmailField("email", blank=True)
    equipment = models.CharField("техника", max_length=180, blank=True)
    message = models.TextField("описание запроса")
    status = models.CharField("статус", max_length=30, choices=STATUS_CHOICES, default=STATUS_NEW)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "сервисная заявка"
        verbose_name_plural = "сервисные заявки"

    def __str__(self):
        return f"{self.contact_name}: {self.equipment or 'заявка'}"
