# AI acknowledgement: OpenAI ChatGPT assisted with this project's code review

import os
import django
from calendar import monthrange
from datetime import date, timedelta
import sched



from django.db import close_old_connections
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from config.models import Maintenance_Schedule
from core import list_equipments,add_equipment, update_equipment,get_equipment_details, delete_equipment
from core import create_work_order,update_work_order, list_work_orders, get_work_order_details, delete_work_order
from core import create_maintenance_schedule, update_maintenance_schedule, list_maintenance_schedules, get_maintenance_schedule_details, delete_maintenance_schedule 
from core import create_maintenance_history, update_maintenance_history, list_maintenance_histories, get_maintenance_history_details, delete_maintenance_history

scheduler = sched.scheduler()

def run_scheduler():
    print("Running the scheduler...")
    today = date.today()

    completed_sche = Maintenance_Schedule.objects.filter(work_status=True)
    for schedule in completed_sche:
        try:
            if schedule.interval <= 0:
                raise ValueError("the interval must be greater than zero.")

            if schedule.interval_unit == "days":
                next_maintenance_date = today + timedelta(days=schedule.interval)
            elif schedule.interval_unit == "weeks":
                next_maintenance_date = today + timedelta(weeks=schedule.interval)
            elif schedule.interval_unit in ("months", "years"):
                months = schedule.interval
                if schedule.interval_unit == "years":
                    months *= 12

                years, month_index = divmod(today.month - 1 + months, 12)
                year = today.year + years
                month = month_index + 1
                day = min(today.day, monthrange(year, month)[1])
                next_maintenance_date = date(year, month, day)
            else:
                raise ValueError(f"invalid interval unit: {schedule.interval_unit}")
        except (ValueError, OverflowError) as error:
            print(f"Could not update maintenance schedule {schedule.pk}: {error}")
            continue

        updated = Maintenance_Schedule.objects.filter(
            pk=schedule.pk,
            work_status=True,
            interval=schedule.interval,
            interval_unit=schedule.interval_unit,
        ).update(
            last_maintenance_date=today,
            next_maintenance_date=next_maintenance_date,
            status="upcoming",
            work_status=False,
        )
        if updated:
            print(f"Next maintenance date for {schedule.equipment.name}: {next_maintenance_date}")

    schedules = Maintenance_Schedule.objects.filter(
        status__in=["upcoming", "due"],
        next_maintenance_date__lte=today,
        work_status=False,
    )

    for schedule in schedules:
        new_status = "overdue" if schedule.next_maintenance_date < today else "due"
        if schedule.status != new_status:
            updated = Maintenance_Schedule.objects.filter(
                pk=schedule.pk,
                status=schedule.status,
                next_maintenance_date=schedule.next_maintenance_date,
                work_status=False,
            ).update(status=new_status)
            if updated:
                print(f"Maintenance {new_status} for equipment: {schedule.equipment.name}")

    scheduler.enter(setup_interval, 1, run_scheduler)

setup_interval = 60  # Check every 60 seconds

if __name__ == "__main__":
    scheduler.enter(setup_interval, 1, run_scheduler)
    scheduler.run()
