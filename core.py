# AI acknowledgement: OpenAI ChatGPT assisted with this project's code review.

from calendar import monthrange
from datetime import date, timedelta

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
        *,
        clear_fields=(),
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
    # An empty field in the GUI can clear a reading. The CLI can still skip it.
    if temperature is not None or "temperature" in clear_fields:
        equipment.temperature = temperature
    if vibration is not None or "vibration" in clear_fields:
        equipment.vibration = vibration
    if operating_hours is not None or "operating_hours" in clear_fields:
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

    if Work_Order.objects.filter(equipment=equipment).exists():
        return f"Cannot delete {equipment.name} as it has associated work orders"

    if Maintenance_Schedule.objects.filter(equipment=equipment).exists():
        return f"Cannot delete {equipment.name} as it has associated maintenance schedules"
    
    equipment.delete()
    return f"Successfully deleted {equipment.name}"


# --------end of equipment management section---------


#------- start of work order management section ---------
def create_work_order(equipment_id: int, fault_description: str, priority: Literal["low", "medium", "high"]) -> str:
    try:
        equipment = Equipment_record.objects.get(pk=equipment_id)
    except Equipment_record.DoesNotExist:
        return f"Equipment with ID {equipment_id} was not found"

    work_order = Work_Order.objects.create(
        equipment=equipment,
        fault_description=fault_description.strip(),
        priority=priority,
    )

    return f"Successfully created work order for {equipment.name}"

def update_work_order(work_order_id: int, fault_description: str | None = None, priority: Literal["low", "medium", "high"] | None = None, status: Literal["pending", "in progress", "completed"] | None = None) -> str:
    try:
        work_order = Work_Order.objects.get(pk=work_order_id)
    except Work_Order.DoesNotExist:
        return f"Work order with ID {work_order_id} was not found"

    if work_order.status.strip().casefold() == "completed":
        return "Completed work orders cannot be edited"
    if status == "completed" and Maintenance_History.objects.filter(work_order=work_order).exists():
        return "This work order already has a maintenance history entry"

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

    if Maintenance_History.objects.filter(work_order=work_order).exists():
        return f"Cannot delete work order for {work_order.equipment.name} as it has associated maintenance history"
    work_order.delete()
    return f"Successfully deleted work order for {work_order.equipment.name}"

# -----end of work order management section-----

#------- start of maintenance schedule management section ---------

INTERVAL_UNITS = ("days", "weeks", "months", "years")


def schedule_status(next_date, today):
    if next_date < today:
        return "overdue"
    return "due" if next_date == today else "upcoming"


def schedule_date(last_date, interval, unit):
    if interval <= 0 or unit not in INTERVAL_UNITS:
        raise ValueError("Enter a positive interval in days, weeks, months, or years.")
    if unit == "days":
        return last_date + timedelta(days=interval)
    if unit == "weeks":
        return last_date + timedelta(weeks=interval)

    months = interval * 12 if unit == "years" else interval
    year_offset, month_index = divmod(last_date.month - 1 + months, 12)
    year, month = last_date.year + year_offset, month_index + 1
    return date(year, month, min(last_date.day, monthrange(year, month)[1]))


def create_maintenance_schedule(equipment_id: int, next_maintenance_date, last_maintenance_date, interval: int, interval_unit: Literal["days", "weeks", "months", "years"], description: str, status: Literal["pending", "in_progress", "completed"]) -> str:
    try:
        equipment = Equipment_record.objects.get(pk=equipment_id)
    except Equipment_record.DoesNotExist:
        return f"Equipment with ID {equipment_id} was not found"

    maintenance_schedule = Maintenance_Schedule.objects.create(
        equipment=equipment,
        next_maintenance_date=next_maintenance_date,
        last_maintenance_date=last_maintenance_date,
        interval=interval,
        interval_unit=interval_unit,
        description=description.strip(),
        status=status
    )

    return f"Successfully created maintenance schedule for {equipment.name}"

def update_maintenance_schedule(
    schedule_id: int,
    next_maintenance_date=None,
    last_maintenance_date=None,
    interval: int | None = None,
    interval_unit: Literal["days", "weeks", "months", "years"] | None = None,
    description: str | None = None,
    status: Literal["upcoming", "due", "overdue"] | None = None,
    work_status: bool | None = None,
) -> str:
    try:
        schedule = Maintenance_Schedule.objects.get(pk=schedule_id)
    except Maintenance_Schedule.DoesNotExist:
        return f"Maintenance schedule with ID {schedule_id} was not found"

    updated_fields = []
    if next_maintenance_date is not None:
        schedule.next_maintenance_date = next_maintenance_date
        updated_fields.append("next_maintenance_date")
    if last_maintenance_date is not None:
        schedule.last_maintenance_date = last_maintenance_date
        updated_fields.append("last_maintenance_date")
    if interval is not None:
        schedule.interval = interval
        updated_fields.append("interval")
    if interval_unit is not None:
        schedule.interval_unit = interval_unit
        updated_fields.append("interval_unit")
    if description is not None:
        schedule.description = description.strip()
        updated_fields.append("description")
    if status is not None:
        schedule.status = status
        updated_fields.append("status")
    if work_status is not None:
        schedule.work_status = work_status
        updated_fields.append("work_status")

    schedule.save(update_fields=updated_fields)
    return f"Successfully updated maintenance schedule for {schedule.equipment.name}"

def list_schedule_dates():
    return Maintenance_Schedule.objects.values_list("id", "equipment__name", "next_maintenance_date")


def list_maintenance_schedules():
    schedules = Maintenance_Schedule.objects.values_list("id", "equipment__name", "status")
    for id, equipment_name, status in schedules:
        yield f"id-{id} | equipment-{equipment_name} | status-{status}"

def get_maintenance_schedule_details(schedule_id: int): 
    try:
        schedule = Maintenance_Schedule.objects.get(pk=schedule_id)
    except Maintenance_Schedule.DoesNotExist:
        return f"Maintenance schedule with ID {schedule_id} was not found"

    return {
        "equipment_name": schedule.equipment.name,
        "next_maintenance_date": schedule.next_maintenance_date,
        "last_maintenance_date": schedule.last_maintenance_date,
        "interval": schedule.interval,
        "interval_unit": schedule.interval_unit,
        "description": schedule.description,
        "status": schedule.status,
        "work_status": schedule.work_status
    }

def delete_maintenance_schedule(schedule_id: int) -> str:
    try:
        schedule = Maintenance_Schedule.objects.get(pk=schedule_id)
    except Maintenance_Schedule.DoesNotExist:
        return f"Maintenance schedule with ID {schedule_id} was not found"

    schedule.delete()
    return f"Successfully deleted maintenance schedule for {schedule.equipment.name}"

# ------end of maintenance schedule management section-----

#------- start of maintenance history management section ---------

def create_maintenance_history(work_order_id: int, maintenance_date, work_performed: str, parts_replaced: str | None = None, currency: str = "USD", cost: float | None = None) -> str:
    try:
        work_order = Work_Order.objects.get(pk=work_order_id)
    except Work_Order.DoesNotExist:
        return f"Work order with ID {work_order_id} was not found"

    maintenance_history = Maintenance_History.objects.create(
        work_order=work_order,
        maintenance_date=maintenance_date,
        work_performed=work_performed.strip(),
        parts_replaced=parts_replaced.strip() if parts_replaced else None,
        currency=currency,
        cost=cost
    )

    return f"Successfully created maintenance history for work order {work_order.id}"

def update_maintenance_history(history_id: int, maintenance_date=None, work_performed: str | None = None, parts_replaced: str | None = None, currency: str | None = None, cost: float | None = None, *, clear_fields=()) -> str:
    try:
        history = Maintenance_History.objects.get(pk=history_id)
    except Maintenance_History.DoesNotExist:
        return f"Maintenance history with ID {history_id} was not found"

    if maintenance_date is not None:
        history.maintenance_date = maintenance_date
    if work_performed is not None:
        history.work_performed = work_performed.strip()
    if parts_replaced is not None or "parts_replaced" in clear_fields:
        history.parts_replaced = parts_replaced.strip() if parts_replaced else None
    if currency is not None:
        history.currency = currency
    if cost is not None or "cost" in clear_fields:
        history.cost = cost

    history.save()
    return f"Successfully updated maintenance history for work order {history.work_order.id}"

def list_maintenance_histories():
    histories = Maintenance_History.objects.values_list("id", "work_order__equipment__name", "maintenance_date")
    for id, equipment_name, maintenance_date in histories:
        yield f"id-{id} | equipment-{equipment_name} | maintenance_date-{maintenance_date}"

def get_maintenance_history_details(history_id: int):
    try:
        history = Maintenance_History.objects.get(pk=history_id)
    except Maintenance_History.DoesNotExist:
        return f"Maintenance history with ID {history_id} was not found"

    return {
        "work_order_id": history.work_order_id,
        "equipment_name": history.work_order.equipment.name,
        "maintenance_date": history.maintenance_date,
        "work_performed": history.work_performed,
        "parts_replaced": history.parts_replaced,
        "currency": history.currency,
        "cost": history.cost
    }

def delete_maintenance_history(history_id: int) -> str:
    try:
        history = Maintenance_History.objects.get(pk=history_id)
    except Maintenance_History.DoesNotExist:
        return f"Maintenance history with ID {history_id} was not found"

    history.delete()
    return f"Successfully deleted maintenance history for work order {history.work_order.id}"

# -----end of maintenance history management section-----
