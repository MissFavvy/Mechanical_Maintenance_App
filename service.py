from config.models import Equipment_record

def add_equipment(name:str, equipment_type:str, location:str, temperature=None, vibration=None, operating_hours=None):

    equipment = Equipment_record.objects.create(
        name=name.title().strip(),
        equipment_type=equipment_type.title().strip(),
        location=location.title().strip()
    )

    if temperature:
        equipment.temperature = temperature
    if vibration:
        equipment.vibration = vibration
    if operating_hours:
        equipment.operating_hours = operating_hours

    equipment.save()

    return f"successfully added {equipment.name}"

def update_equipment(
        equipment_id: int,
        name: str | None = None,
        equipment_type: str | None = None,
        location: str | None = None,
        temperature: float | None = None,
        vibration: float | None = None,
        operating_hours: int | None = None,
        ) -> str:

    try:
        equipment = Equipment_record.objects.get(pk=equipment_id)
    except Equipment_record.DoesNotExist:
        return f"Equipment with {equipment_id} does not exist"

    if name is not None:
        equipment.name = name.strip().title()
    if equipment_type is not None:
        equipment.equipment_type = equipment_type.strip().title()
    if location is not None:
        equipment.location = location.strip().title()
    if temperature is not None:
        equipment.temperature = temperature
    if vibration is not None:
        equipment.vibration = vibration
    if operating_hours is not None:
        equipment.operating_hours = operating_hours

    equipment.save()
    return f"Successfully updated {equipment.name}"

def list_equipments():
    equipments = Equipment_record.objects.values_list("id","name")
    for id, name  in  equipments:
        yield f"id-{id} | name-{name}"
 


def get_equipment_details(id:int):

    try:
        equipment = Equipment_record.objects.get(pk = id)
    except Equipment_record.DoesNotExist:
        return f"Equipment Record with id {id} not found"

    return {
        "name": equipment.name,
        "equipment_type": equipment.equipment_type,
        "location": equipment.location,
        "temperature": equipment.temperature,
        "vibration": equipment.vibration,
        "operating_hours": equipment.operating_hours
    }

def delete_equipment(equipment_id: int) -> str:
    try:
        equipment = Equipment_record.objects.get(pk=equipment_id)
    except Equipment_record.DoesNotExist:
        return f"Equipment with ID {equipment_id} was not found"

    equipment.delete()
    return f"Successfully deleted {equipment.name}"


