# AI acknowledgement: OpenAI ChatGPT assisted with this project's code review.

import os
import django
from datetime import date

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from core import list_equipments,add_equipment, update_equipment,get_equipment_details, delete_equipment
from core import create_work_order,update_work_order, list_work_orders, get_work_order_details, delete_work_order
from core import schedule_date, schedule_status
from core import create_maintenance_schedule, update_maintenance_schedule, list_maintenance_schedules, get_maintenance_schedule_details, delete_maintenance_schedule 
from core import create_maintenance_history, update_maintenance_history, list_maintenance_histories, get_maintenance_history_details, delete_maintenance_history


general_loop = True
while general_loop == True:
    print("""
    Mechanical Maintenance Management System

    1) Equipment Management
    2) Work Order
    3) Maintenance Scheduling
    4) Maintenance History
    5) Exit System
    """)
    try:
        option = int(input("Insert Option e.g 1 : "))
    except ValueError:
        print("Invalid selection. Enter a number from 1 to 5.")
        continue

    if option not in range(1, 6):
        print("Invalid selection. Enter a number from 1 to 5.")
        continue
    if option == 5:
        general_loop = False
        break

    equipment_loop = True
    while equipment_loop == True:
        # print(option)

        # code section for managing equipments
        if option == 1:
            print("""
            Equipment Management
            1) Add Equipment
            2) Update Equipment
            3) List Equipments
            4) Get Equipment Details
            5) Delete Equipment
            6) Back to Main Menu
            """)

            try:
                selection = int(input("""Insert Option e.g 1 : """))
            except ValueError:
                print("Invalid selection. Enter a number from 1 to 6.")
                continue
            print(30 * "-")

            if selection == 1:
                name = input("Enter Equipment Name: ")

                equipment_type = input("Enter Equipment Type: ")
                location = input("Enter Equipment Location: ")

                temperature = input("Enter Equipment Temperature: ")
                if temperature == "":
                    temperature = None
                else:
                    temperature = float(temperature)  
                    
                vibration = input("Enter Equipment Vibration: ")
                if vibration == "":
                    vibration = None
                else:
                    vibration = float(vibration)

                operating_hours = input("Enter Equipment Operating Hours: ")
                if operating_hours == "":
                    operating_hours = None
                else:
                    operating_hours = float(operating_hours)

                result = add_equipment(name, equipment_type, location, temperature, vibration, operating_hours)
                print(result)

            elif selection == 2:
                equipment_id = int(input("Enter Equipment ID: "))
                fetched_equipment = get_equipment_details(equipment_id)
                if isinstance(fetched_equipment, str):
                    print(fetched_equipment)
                else:
                    name = input(f"Enter Equipment Name [{fetched_equipment['name']}]: ")
                    if name == "":
                        name = None
                    else:   
                        name = name.strip()

                    equipment_type = input(f"Enter Equipment Type [{fetched_equipment['equipment_type']}]: ")
                    if equipment_type == "":
                        equipment_type = None
                    else:
                        equipment_type = equipment_type.strip()

                    location = input(f"Enter Equipment Location [{fetched_equipment['location']}]: ")
                    if location == "":
                        location = None
                    else:
                        location = location.strip()

                    temperature = input(f"Enter Equipment Temperature [{fetched_equipment['temperature']}]: ")
                    if temperature == "":
                        temperature = None
                    else:
                        temperature = float(temperature)
                    vibration = input(f"Enter Equipment Vibration [{fetched_equipment['vibration']}]: ")
                    if vibration == "":
                        vibration = None
                    else:
                        vibration = float(vibration)
                    operating_hours = input(f"Enter Equipment Operating Hours [{fetched_equipment['operating_hours']}]: ")
                    if operating_hours == "":
                        operating_hours = None
                    else:
                        operating_hours = float(operating_hours)  


                    result = update_equipment(
                        equipment_id,
                        name=name if name else None,    
                        equipment_type=equipment_type if equipment_type else None,
                        location=location if location else None,
                        temperature=temperature if temperature else None,
                        vibration=vibration if vibration else None,
                        operating_hours=operating_hours if operating_hours else None
                    )
                    print(result)

            elif selection == 3:
                for equipment in list_equipments():
                    print(equipment)

            elif selection == 4:
                equipment_id = int(input("Enter Equipment ID: "))
                fetched_equipment = get_equipment_details(equipment_id)
                if isinstance(fetched_equipment, str):
                    print(fetched_equipment)
                else:
                    print(30 * "-")
                    print(f"Equipment Name: {fetched_equipment['name']}")
                    print(f"Equipment Type: {fetched_equipment['equipment_type']}")
                    print(f"Equipment Location: {fetched_equipment['location']}")
                    print(f"Equipment Temperature: {fetched_equipment['temperature']}")
                    print(f"Equipment Vibration: {fetched_equipment['vibration']}")
                    print(f"Equipment Operating Hours: {fetched_equipment['operating_hours']}")

            elif selection == 5:
                equipment_id = int(input("Enter Equipment ID: "))
                result = delete_equipment(equipment_id)
                print(result)

            elif selection == 6:
                equipment_loop = False
                break

            else:
                print("Invalid selection. Please try again.")
            
            # for equipment in list_equipments():
            #     print(equipment)
                
        elif option == 2:
            print("""
            Work Order Management
            1) Create Work Order
            2) Update Work Order
            3) List Work Orders
            4) Get Work Order Details
            5) Delete Work Order
            6) Back to Main Menu
            """)
            
            try:
                selection = int(input("""Insert Option e.g 1 : """))
            except ValueError:
                print("Invalid selection. Enter a number from 1 to 6.")
                continue
            print(30 * "-")

            if selection == 1:
                equipment_id = int(input("Enter Equipment ID: "))
                fault_description = input("Enter Fault Description: ")
                priority = input("Enter Priority (high, medium, low): ")

                result = create_work_order(equipment_id, fault_description, priority)
                print(result)

            elif selection == 2:
                work_order_id = int(input("Enter Work Order ID: "))
                fetched_work_order = get_work_order_details(work_order_id)
                if isinstance(fetched_work_order, str):
                    print(fetched_work_order)
                else:
                    fault_description = input(f"Enter Fault Description [{fetched_work_order['fault_description']}]: ")
                    if fault_description == "":
                        fault_description = None
                    else:
                        fault_description = fault_description.strip()

                    priority = input(f"Enter Priority [{fetched_work_order['priority']}]: ")
                    if priority == "":
                        priority = None
                    else:
                        priority = priority.strip()

                    status = input(f"Enter Status [{fetched_work_order['status']}]: ")
                    if status == "":
                        status = None
                    else:
                        status = status.strip()

                    result = update_work_order(
                        work_order_id,
                        fault_description=fault_description if fault_description else None,
                        priority=priority if priority else None,
                        status=status if status else None
                    )

                    if result == "Successfully updated work order" and status == "completed":
                        # create a maintenance history
                        maintenance_history = create_maintenance_history(
                            work_order_id=work_order_id,
                            maintenance_date=date.today(),
                            work_performed=fetched_work_order['fault_description'],
                            parts_replaced="",
                            cost=0.0,
                            currency="USD"
                        )
                        print(f"Maintenance history created: {maintenance_history}")
                        
                    print(result)

            elif selection == 3:
                for work_order in list_work_orders():
                    print(work_order)

            elif selection == 4:
                work_order_id = int(input("Enter Work Order ID: "))
                fetched_work_order = get_work_order_details(work_order_id)
                if isinstance(fetched_work_order, str):
                    print(fetched_work_order)
                else:
                    print(30 * "-")
                    print(f"Equipment Name: {fetched_work_order['equipment_name']}")
                    print(f"Fault Description: {fetched_work_order['fault_description']}")
                    print(f"Priority: {fetched_work_order['priority']}")
                    print(f"Status: {fetched_work_order['status']}")

            elif selection == 5:
                work_order_id = int(input("Enter Work Order ID: "))
                result = delete_work_order(work_order_id)
                print(result)

            elif selection == 6:
                equipment_loop = False
                break

            else:
                print("Invalid selection. Please try again.")

        elif option == 3:
            print("""
            Maintenance Scheduling Management
            1) Create Maintenance Schedule
            2) Update Maintenance Schedule
            3) List Maintenance Schedules
            4) Get Maintenance Schedule Details
            5) Delete Maintenance Schedule
            6) Back to Main Menu
            """)
            
            try:
                selection = int(input("""Insert Option e.g 1 : """))
            except ValueError:
                print("Invalid selection. Enter a number from 1 to 6.")
                continue
            print(30 * "-")

            if selection == 1:
                equipment_id = int(input("Enter Equipment ID: "))
                description = input("Enter Maintenance Task: ")
                last_maintenance_date = input("Enter Last Maintenance Date (YYYY-MM-DD): ")
                interval_unit = input("Enter Interval Unit (days, weeks, months, years): ").strip().lower()
                try:
                    last_maintenance_date = date.fromisoformat(last_maintenance_date.strip())
                    interval = int(input("Enter Interval: "))
                    next_maintenance_date = schedule_date(last_maintenance_date, interval, interval_unit)
                except (ValueError, OverflowError) as error:
                    print(f"Could not create maintenance schedule: {error}")
                    continue

                status = schedule_status(next_maintenance_date, date.today())

                result = create_maintenance_schedule(
                    equipment_id,
                    next_maintenance_date,
                    last_maintenance_date,
                    interval,
                    interval_unit,
                    description,
                    status
                )
                print(result)
                if result.startswith("Successfully"):
                    print(f"Next Maintenance Date: {next_maintenance_date}")
                    print(f"Status: {status}")

            elif selection == 2:
                schedule_id = int(input("Enter Maintenance Schedule ID: "))
                fetched_schedule = get_maintenance_schedule_details(schedule_id)
                if isinstance(fetched_schedule, str):
                    print(fetched_schedule)
                else:
                    last_maintenance_date = input(f"Enter Last Maintenance Date [{fetched_schedule['last_maintenance_date']}]: ").strip()
                    interval = input(f"Enter Interval [{fetched_schedule['interval']}]: ").strip()
                    interval_unit = input(f"Enter Interval Unit [{fetched_schedule['interval_unit']}]: ").strip().lower()

                    try:
                        last_maintenance_date = date.fromisoformat(last_maintenance_date) if last_maintenance_date else fetched_schedule["last_maintenance_date"]
                        interval = int(interval) if interval else fetched_schedule["interval"]
                        interval_unit = interval_unit or fetched_schedule["interval_unit"]

                        # Recalculate the next date when the schedule timing changes.
                        next_maintenance_date = fetched_schedule["next_maintenance_date"]
                        if (last_maintenance_date, interval, interval_unit) != (
                            fetched_schedule["last_maintenance_date"],
                            fetched_schedule["interval"],
                            fetched_schedule["interval_unit"],
                        ):
                            next_maintenance_date = schedule_date(last_maintenance_date, interval, interval_unit)
                    except (ValueError, OverflowError) as error:
                        print(f"Could not update maintenance schedule: {error}")
                        continue

                    status = schedule_status(next_maintenance_date, date.today())
                    description = input(f"Enter Description [{fetched_schedule['description']}]: ")
                    if description == "":
                        description = None
                    else:
                        description = description.strip()

                    current_work_status = "yes" if fetched_schedule["work_status"] else "no"
                    work_status = input(f"Is the maintenance work complete? (yes/no) [{current_work_status}]: ").strip().lower()
                    if work_status == "":
                        work_status = None
                    elif work_status in ("yes", "true"):
                        work_status = True
                    elif work_status in ("no", "false"):
                        work_status = False
                    else:
                        print("Invalid work status. Enter yes or no.")
                        continue

                    result = update_maintenance_schedule(
                        schedule_id,
                        next_maintenance_date=next_maintenance_date,
                        last_maintenance_date=last_maintenance_date,
                        interval=interval,
                        interval_unit=interval_unit,
                        description=description if description else None,
                        status=status,
                        work_status=work_status
                    )
                    print(result)
                    if result.startswith("Successfully"):
                        print(f"Next Maintenance Date: {next_maintenance_date}")
                        print(f"Status: {status}")

            elif selection == 3:
                for schedule in list_maintenance_schedules():
                    print(schedule)

            elif selection == 4:
                schedule_id = int(input("Enter Maintenance Schedule ID: "))
                fetched_schedule = get_maintenance_schedule_details(schedule_id)
                if isinstance(fetched_schedule, str):
                    print(fetched_schedule)
                else:
                    print(30 * "-")
                    print(f"Equipment Name: {fetched_schedule['equipment_name']}")
                    print(f"Next Maintenance Date: {fetched_schedule['next_maintenance_date']}")
                    print(f"Last Maintenance Date: {fetched_schedule['last_maintenance_date']}")
                    print(f"Interval: {fetched_schedule['interval']}")
                    print(f"Interval Unit: {fetched_schedule['interval_unit']}")
                    print(f"Description: {fetched_schedule['description']}")
                    print(f"Status: {fetched_schedule['status']}")

            elif selection == 5:
                schedule_id = int(input("Enter Maintenance Schedule ID: "))
                result = delete_maintenance_schedule(schedule_id)
                print(result)

            elif selection == 6:
                equipment_loop = False
                break

            else:
                print("Invalid selection. Please try again.")


        elif option == 4:
            print("""
            Maintenance History Management
        
            1) Update Maintenance History
            2) List Maintenance Histories
            3) Get Maintenance History Details
            4) Delete Maintenance History
            5) Back to Main Menu
            """)
            
            try:
                selection = int(input("""Insert Option e.g 1 : """))
            except ValueError:
                print("Invalid selection. Enter a number from 1 to 5.")
                continue
            print(30 * "-")

            if selection == 1:
                history_id = int(input("Enter Maintenance History ID: "))
                fetched_history = get_maintenance_history_details(history_id)
                if isinstance(fetched_history, str):
                    print(fetched_history)
                else:
                    maintenance_date = input(f"Enter Maintenance Date [{fetched_history['maintenance_date']}]: ")
                    if maintenance_date == "":
                        maintenance_date = None
                    else:
                        maintenance_date = maintenance_date.strip()

                    work_performed = input(f"Enter Work Performed [{fetched_history['work_performed']}]: ")
                    if work_performed == "":
                        work_performed = None
                    else:
                        work_performed = work_performed.strip()

                    parts_replaced = input(f"Enter Parts Replaced [{fetched_history['parts_replaced']}]: ")
                    if parts_replaced == "":
                        parts_replaced = None
                    else:
                        parts_replaced = parts_replaced.strip()

                    cost = input(f"Enter Cost [{fetched_history['cost']}]: ")
                    if cost == "":
                        cost = None
                    else:
                        cost = float(cost)

                    currency = input(f"Enter Currency [{fetched_history['currency']}]: ")
                    if currency == "":
                        currency = None
                    else:
                        currency = currency.strip()

                    result = update_maintenance_history(
                        history_id,
                        maintenance_date=maintenance_date if maintenance_date else None,
                        work_performed=work_performed if work_performed else None,
                        parts_replaced=parts_replaced if parts_replaced else None,
                        cost=cost if cost else None,
                        currency=currency if currency else None
                    )
                    print(result)

            elif selection == 2:
                for history in list_maintenance_histories():
                    print(history)

            elif selection == 3:
                history_id = int(input("Enter Maintenance History ID: "))
                fetched_history = get_maintenance_history_details(history_id)
                if isinstance(fetched_history, str):
                    print(fetched_history)
                else:
                    print(30 * "-")
                    print(f"Work Order ID: {fetched_history['work_order_id']}")
                    print(f"Maintenance Date: {fetched_history['maintenance_date']}")
                    print(f"Work Performed: {fetched_history['work_performed']}")
                    print(f"Parts Replaced: {fetched_history['parts_replaced']}")
                    print(f"Cost: {fetched_history['cost']}")
                    print(f"Currency: {fetched_history['currency']}")

            elif selection == 4:
                history_id = int(input("Enter Maintenance History ID: "))
                result = delete_maintenance_history(history_id)
                print(result)

            elif selection == 5:
                equipment_loop = False
                break

            else:
                print("Invalid selection. Please try again.")


    
