from pathlib import Path
from zipfile import ZipFile
import re
import xml.etree.ElementTree as ET

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from portal.models import Enterprise, Equipment, OperationLocation, RepairSite, RuntimeEntry


MAIN_NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
REL_NS = {"r": "http://schemas.openxmlformats.org/package/2006/relationships"}


def clean_value(value):
    if value is None:
        return ""
    return str(value).strip()


def normalize_model_for_identifier(value):
    return clean_value(value).replace("-", " ")


def warranty_status(value):
    normalized = clean_value(value).lower().replace("ё", "е")
    if normalized == "гарантия":
        return Equipment.WARRANTY_YES
    return Equipment.WARRANTY_NO


def build_identifier(location, model, factory_number, garage_number):
    parts = [clean_value(location), normalize_model_for_identifier(model)]
    identifier = " ".join(part for part in parts if part)
    details = []
    if factory_number:
        details.append(f"зав.№ {factory_number}")
    if garage_number:
        details.append(f"гар.№ {garage_number}")
    if details:
        identifier = f"{identifier}, {', '.join(details)}"
    return identifier


def column_index(cell_reference):
    letters = re.sub(r"[^A-Z]", "", cell_reference.upper())
    index = 0
    for letter in letters:
        index = index * 26 + ord(letter) - ord("A") + 1
    return index - 1


def read_shared_strings(archive):
    try:
        xml_data = archive.read("xl/sharedStrings.xml")
    except KeyError:
        return []
    root = ET.fromstring(xml_data)
    strings = []
    for item in root.findall("m:si", MAIN_NS):
        strings.append("".join(text.text or "" for text in item.findall(".//m:t", MAIN_NS)))
    return strings


def worksheet_path(archive, sheet_name):
    workbook = ET.fromstring(archive.read("xl/workbook.xml"))
    rels = ET.fromstring(archive.read("xl/_rels/workbook.xml.rels"))
    rel_targets = {
        rel.attrib["Id"]: rel.attrib["Target"]
        for rel in rels.findall("r:Relationship", REL_NS)
    }
    for sheet in workbook.findall("m:sheets/m:sheet", MAIN_NS):
        if sheet.attrib.get("name") == sheet_name:
            rel_id = sheet.attrib["{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"]
            target = rel_targets[rel_id]
            normalized = target.lstrip("/")
            return normalized if normalized.startswith("xl/") else "xl/" + normalized
    names = [sheet.attrib.get("name", "") for sheet in workbook.findall("m:sheets/m:sheet", MAIN_NS)]
    raise CommandError(f"Sheet '{sheet_name}' not found. Available: {', '.join(names)}")


def cell_value(cell, shared_strings):
    cell_type = cell.attrib.get("t")
    if cell_type == "inlineStr":
        return "".join(text.text or "" for text in cell.findall(".//m:t", MAIN_NS))
    value = cell.find("m:v", MAIN_NS)
    if value is None or value.text is None:
        return ""
    if cell_type == "s":
        return shared_strings[int(value.text)]
    return value.text


def load_xlsx_rows(path, sheet_name):
    with ZipFile(path) as archive:
        shared_strings = read_shared_strings(archive)
        sheet_xml = ET.fromstring(archive.read(worksheet_path(archive, sheet_name)))
        rows = []
        for row in sheet_xml.findall(".//m:sheetData/m:row", MAIN_NS):
            values = []
            for cell in row.findall("m:c", MAIN_NS):
                index = column_index(cell.attrib["r"])
                while len(values) <= index:
                    values.append("")
                values[index] = cell_value(cell, shared_strings)
            rows.append(values)
        return rows


class Command(BaseCommand):
    help = "Imports equipment, repair sites, owners and locations from techiks.xlsx."

    def add_arguments(self, parser):
        parser.add_argument("xlsx_path", help="Path to the Excel workbook.")
        parser.add_argument("--sheet", default="techniks", help="Worksheet name.")

    @transaction.atomic
    def handle(self, *args, **options):
        xlsx_path = Path(options["xlsx_path"])
        if not xlsx_path.exists():
            raise CommandError(f"File not found: {xlsx_path}")

        sheet_name = options["sheet"]
        rows = load_xlsx_rows(xlsx_path, sheet_name)[1:]

        RuntimeEntry.objects.all().delete()
        Equipment.objects.all().delete()
        OperationLocation.objects.all().delete()
        RepairSite.objects.all().delete()
        Enterprise.objects.all().delete()

        enterprises = {}
        repair_sites = {}
        locations = {}
        equipment_count = 0

        for row_number, row in enumerate(rows, start=2):
            area = clean_value(row[0] if len(row) > 0 else "")
            owner_title = clean_value(row[1] if len(row) > 1 else "")
            location_title = clean_value(row[2] if len(row) > 2 else "")
            equipment_model = clean_value(row[3] if len(row) > 3 else "")
            factory_number = clean_value(row[4] if len(row) > 4 else "")
            garage_number = clean_value(row[5] if len(row) > 5 else "")
            warranty = clean_value(row[6] if len(row) > 6 else "")

            if not any([area, owner_title, location_title, equipment_model, factory_number, garage_number]):
                continue
            if not area or not owner_title or not location_title or not equipment_model:
                self.stdout.write(self.style.WARNING(f"Row {row_number} skipped: required fields are empty."))
                continue

            enterprise = enterprises.get(owner_title)
            if enterprise is None:
                enterprise, _ = Enterprise.objects.get_or_create(title=owner_title)
                enterprises[owner_title] = enterprise

            repair_site = repair_sites.get(area)
            if repair_site is None:
                repair_site, _ = RepairSite.objects.get_or_create(title=area)
                repair_sites[area] = repair_site

            location_key = (area, owner_title, location_title)
            location = locations.get(location_key)
            if location is None:
                location, _ = OperationLocation.objects.get_or_create(
                    repair_site=repair_site,
                    enterprise=enterprise,
                    title=location_title,
                )
                locations[location_key] = location

            Equipment.objects.create(
                title=equipment_model,
                equipment_identifier=build_identifier(location_title, equipment_model, factory_number, garage_number),
                owner=enterprise,
                location=location,
                factory_number=factory_number,
                garage_number=garage_number,
                warranty_status=warranty_status(warranty),
            )
            equipment_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                "Imported: "
                f"{len(enterprises)} enterprises, "
                f"{len(repair_sites)} repair sites, "
                f"{len(locations)} locations, "
                f"{equipment_count} equipment items."
            )
        )
