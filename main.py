# AI acknowledgement: OpenAI ChatGPT assisted with this project's code review.

import os

import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from config.models import Equipment_record

equipment_data = [
    ("Water Pump", "Pump", "Plant Room"),
    ("Air Compressor", "Compressor", "Workshop"),
    ("Backup Generator", "Generator", "Power Room"),
    ("Cooling Fan", "Fan", "Warehouse"),
    ("Conveyor Belt", "Conveyor", "Production Floor"),
]

if __name__ == "__main__":
    for name, equipment_type, location in equipment_data:
        Equipment_record.objects.get_or_create(
            name=name,
            equipment_type=equipment_type,
            location=location,
        )

    for equipment in Equipment_record.objects.order_by("pk"):
        print(f"{equipment.name} | {equipment.equipment_type} | {equipment.location}")