import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from service import list_equipments,add_equipment, update_equipment,get_equipment_details, delete_equipment 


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
    option = int(input("Insert Option e.g 1 : "))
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

            selection = int(input("""Insert Option e.g 1 : """))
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
            
            # for equipment in list_equipments():
            #     print(equipment)
                



    