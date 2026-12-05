from config.models import Equipment_record, Work_Order, Maintenance_Schedule, Maintenance_History
from typing import Literal


# start of equipment management section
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
    # this section should not be able to delete
    #equipment that has a work order ,maintenance schedule or maintenance history
    try:
        equipment = Equipment_record.objects.get(pk=equipment_id)
    except Equipment_record.DoesNotExist:
        return f"Equipment with ID {equipment_id} was not found"

    equipment.delete()
    return f"Successfully deleted {equipment.name}"


# --------end of equipment management section---------


#------- start of work order management section ---------
def create_work_order(equipment_id: int, fault_description: str, priority: Literal["low", "medium", "high"], status: Literal["open", "in_progress", "closed"]) -> str:
    try:
        equipment = Equipment_record.objects.get(pk=equipment_id)
    except Equipment_record.DoesNotExist:
        return f"Equipment with ID {equipment_id} was not found"

    work_order = Work_Order.objects.create(
        equipment=equipment,
        fault_description=fault_description.strip(),
        priority=priority,
        status=status
    )

    return f"Successfully created work order for {equipment.name}"

def update_work_order(work_order_id: int, fault_description: str | None = None, priority: Literal["low", "medium", "high"] | None = None, status: Literal["open", "in_progress", "closed"] | None = None) -> str:
    try:
        work_order = Work_Order.objects.get(pk=work_order_id)
    except Work_Order.DoesNotExist:
        return f"Work order with ID {work_order_id} was not found"

    if fault_description is not None:
        work_order.fault_description = fault_description.strip()
    if priority is not None:
        work_order.priority = priority
    if status is not None:
        work_order.status = status

    work_order.save()
    return f"Successfully updated work order"
    
def list_work_orders():
    work_orders = Work_Order.objects.values_list("id", "equipment__name", "status")
    for id, equipment_name, status in work_orders:
        yield f"id-{id} | equipment-{equipment_name} | status-{status}"

def get_work_order_details(work_order_id: int):
    try:
        work_order = Work_Order.objects.get(pk=work_order_id)
    except Work_Order.DoesNotExist:
        return f"Work order with ID {work_order_id} was not found"

    return {
        "equipment_name": work_order.equipment.name,
        "fault_description": work_order.fault_description,
        "priority": work_order.priority,
        "status": work_order.status
    }

def delete_work_order(work_order_id: int) -> str:
    try:
        work_order = Work_Order.objects.get(pk=work_order_id)
    except Work_Order.DoesNotExist:
        return f"Work order with ID {work_order_id} was not found"

    work_order.delete()
    return f"Successfully deleted work order for {work_order.equipment.name}"

# -----end of work order management section-----

