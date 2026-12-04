import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from service import list_equipments,add_equipment, update_equipment,get_equipment_details, delete_equipment 

print("""
    Mechanical Maintenance Management System

    1) Equipment Management
    2) Work Order
    3) Maintenance Scheduling
    4) Maintenance History
    5) Exit System
""")

option = int(input("Insert Option e.g 1 : "))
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
        temperature = float(input("Enter Equipment Temperature: "))
        vibration = float(input("Enter Equipment Vibration: "))
        operating_hours = float(input("Enter Equipment Operating Hours: "))
        result = add_equipment(name, equipment_type, location, temperature, vibration, operating_hours)
        print(result)

    elif selection == 3:
        for equipment in list_equipments():
            print(equipment)
    
    # for equipment in list_equipments():
    #     print(equipment)
        



    