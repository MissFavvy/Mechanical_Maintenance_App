# GenAI Acknowledgement:
# ChatGPT (OpenAI, https://chatgpt.com/) was used to review the code blocks.

# Importing my shared functions and datetime for recording maintenance history dates
from maintenance_core import (
    load_data, save_data, find_record, generate_id,
    parse_date, calculate_next_maintenance_date,
    check_maintenance_status
)
from datetime import datetime

# Loading previously saved equipment records
equipment_list = load_data("equipment_data.json")

# Keeping track of the last used ID numbers
id_counters = load_data("id_counters.json")

# Loading previously saved work orders
work_order_list = load_data("work_orders.json")

# Loading previously saved maintenance schedules
maintenance_schedule_list = load_data("maintenance_schedule.json")

# Loading previously saved maintenance history
maintenance_history_list = load_data("maintenance_history.json")

# Defining a custom exception for canceling an operation
class OperationCancelled(Exception):
    pass

# Checking for cancellation before processing the user's input
def operation_input(prompt):
    value = input(prompt)
    if value.strip().casefold() == "cancel":
        raise OperationCancelled
    return value

# Handling canceled operations and returning the user to the main menu
def cancellable(function):
    def run():
        print("Type cancel at any prompt to return to the main menu.")
        try:
            function()
        except OperationCancelled:
            print("Operation canceled. No changes were saved.")
    return run

# Making sure required text fields are not left empty
def required_text(prompt, error_message):
    while True:
        value = operation_input(prompt).strip()
        if value:
            return value
        print(error_message)

# Accepting numerical readings or storing unavailable readings as None
def optional_number(prompt, field_name):
    while True:
        value = operation_input(prompt).strip()
        if value == "":
            return None
        try:
            return float(value)
        except ValueError:
            print(f"Invalid {field_name}. Please enter a number.")

# Checking that an equipment ID belongs to registered equipment
def registered_equipment(prompt):
    while True:
        equipment_id = required_text(
            prompt,
            "Equipment ID cannot be empty. Please try again."
        )

        equipment = find_record(equipment_list, equipment_id)
        if equipment is not None:
            return equipment
        print("Equipment ID not found. Please enter a valid equipment ID.")

# Checking that the entered value is one of the allowed options
def valid_option(prompt, options, error_message):
    while True:
        value = operation_input(prompt).strip().title()
        if value in options:
            return value
        print(error_message)

# Allowing the user to select a maintenance interval unit
def select_interval_unit():
    units = {
        "1": "Days",
        "2": "Months",
        "3": "Years"
    }

    while True:
        print("\nSelect maintenance interval unit:")
        print("1. Days")
        print("2. Months")
        print("3. Years")

        choice = operation_input("Enter your choice: ").strip()
        if choice in units:
            return units[choice]
        print("Invalid choice. Please select 1, 2 or 3.")

# Accepting only whole-number maintenance intervals greater than zero
def positive_interval(interval_unit):
    while True:
        value = operation_input(
            f"Enter maintenance interval ({interval_unit}): "
        ).strip()

        try:
            interval = int(value)
            if interval > 0:
                return interval
            print("Maintenance interval must be greater than zero.")
        except ValueError:
            print("Invalid interval. Please enter a whole number.")

# Displaying the new record for review before saving
def confirm_save(record):
    print("\nReview the new record:")
    print("------------------------------")

    # Displaying the new record with readable labels and missing values as null
    for key, value in record.items():
        label = key.replace("_", " ").title()
        
        if key == "id":
            if value.startswith("EQ"):
                label = "Equipment ID"
            elif value.startswith("WO"):
                label = "Work Order ID"
            elif value.startswith("MS"):
                label = "Schedule ID"
        elif key == "equipment_id":
            label = "Equipment ID"

        if key == "maintenance_interval":
            unit = record["interval_unit"]

            if value == 1:
                unit = unit.rstrip("s")

            print(label + ":", value, unit)

        elif key == "interval_unit":
            continue

        elif value is None or value == "":
            print(label + ": null")

        else:
            print(label + ":", value)
    print("------------------------------")
    print()

    while True:
        print("1. Save")
        print("2. Cancel")
        choice = operation_input("Enter your choice: ").strip()
        if choice == "1":
            return True
        if choice == "2":
            print("Operation canceled. No changes were saved.")
            return False
        print("Invalid choice. Please select 1 or 2.")

# Registering new equipment with a generated equipment ID
@cancellable
def add_new_equipment():
    # Generating the next ID without changing the counter until saving
    equipment_number, equipment_id = generate_id(id_counters, "last_equipment_id", "EQ")
    print("Generated Equipment ID:", equipment_id)

    # Getting the required equipment details
    equipment_name = required_text(
        "Enter equipment name: ",
        "Equipment name cannot be empty. Please try again."
    ).title()

    equipment_type = required_text(
        "Enter equipment type: ",
        "Equipment type cannot be empty. Please try again."
    ).title()

    equipment_location = required_text(
        "Enter equipment location: ",
        "Equipment location cannot be empty. Please try again."
    ).title()

    # Getting equipment readings and allowing unavailable readings
    temperature = optional_number(
        "Enter equipment temperature (press Enter if unavailable): ",
        "temperature"
    )

    vibration = optional_number(
        "Enter equipment vibration (press Enter if unavailable): ",
        "vibration"
    )

    operating_hours = optional_number(
        "Enter equipment operating hours (press Enter if unavailable): ",
        "operating hours"
    )

    # Storing the equipment details in a dictionary
    new_equipment = {
         "id": equipment_id,
         "name": equipment_name,
         "type": equipment_type,
         "location": equipment_location,
         "temperature": temperature,
         "vibration": vibration,
         "operating_hours": operating_hours
    }

    # Confirming the new equipment before saving the record and ID counter
    if not confirm_save(new_equipment):
        return

    id_counters["last_equipment_id"] = equipment_number
    equipment_list.append(new_equipment)
    save_data("equipment_data.json", equipment_list)
    save_data("id_counters.json", id_counters)

# Displaying equipment details without repeating the same code
def display_equipment(equipment):
    print("------------------------------")
    print("Equipment ID:", equipment["id"])
    print("Name:", equipment["name"])
    print("Type:", equipment["type"])
    print("Location:", equipment["location"])

    # Displaying missing equipment readings as null
    for label, key in [
        ("Temperature", "temperature"),
        ("Vibration", "vibration"),
        ("Operating Hours", "operating_hours")
    ]:
        value = equipment.get(key)
        if value is None:
            print(label + ": null")
        else:
            print(label + ":", value)

# Displaying all saved equipment records
def view_equipment():
    # Showing a message when no equipment records exist
    if not equipment_list:
        print("No equipment records found.")
        return
    print("\nEquipment Records:")

    # Displaying each saved equipment record
    for equipment in equipment_list:
        display_equipment(equipment)
    print("------------------------------")
    print()
       
# Searching for equipment by ID regardless of letter case
@cancellable
def search_equipment():
    search_id = operation_input("Enter equipment ID to search: ").strip()

    # Finding the equipment using the shared search function
    equipment = find_record(equipment_list, search_id)
    if equipment is not None:
        print("Equipment found!")
        display_equipment(equipment)
        print("------------------------------")
        print()
    else:
        print("Equipment not found. Please check the equipment ID.")

# Updating equipment details before saving the changes
@cancellable
def update_equipment_details():
    equipment_id = operation_input("Enter the equipment ID you want to update: ").strip()

    equipment = find_record(equipment_list, equipment_id)
    if equipment is not None:
        print("Equipment found!")
        display_equipment(equipment)
        print("------------------------------")
        print()

        # Using a copy to keep the original equipment details unchanged until saving
        updated_equipment = equipment.copy()
        while True:
            print("\nWhat would you like to update?")
            print("1. Equipment Name")
            print("2. Equipment Type")
            print("3. Equipment Location")
            print("4. Temperature")
            print("5. Vibration")
            print("6. Operating Hours")
            print("7. Save Changes")
            print("8. Cancel")

            choice = operation_input("Enter your choice: ").strip()
            if choice in ["1", "2", "3"]:
                # Checking that the required equipment text fields are not empty
                fields = {
                    "1": ("name", "equipment name"),
                    "2": ("type", "equipment type"),
                    "3": ("location", "equipment location")
                }

                field, field_name = fields[choice]
                updated_equipment[field] = required_text(
                    f"Enter new {field_name}: ",
                    f"{field_name.title()} cannot be empty."
                ).title()

            elif choice in ["4", "5", "6"]:
                # Storing missing readings as None and converting other entries to numbers
                fields = {
                    "4": ("temperature", "temperature"),
                    "5": ("vibration", "vibration"),
                    "6": ("operating_hours", "operating hours")
                }

                field, field_name = fields[choice]
                updated_equipment[field] = optional_number(
                    f"Enter new {field_name} (press Enter if unavailable): ",
                    field_name
                )
            elif choice == "7":
                # Saving all equipment changes together in the JSON file
                equipment.update(updated_equipment)
                save_data("equipment_data.json", equipment_list)
                print("Equipment details updated successfully!")
                return

            elif choice == "8":
                # Leaving the original equipment record unchanged when canceled
                print("Update canceled. No changes were saved.")
                return

            else:
                print("Invalid choice. Please select 1 to 8.")

            print("\nCurrent changes:")
            display_equipment(updated_equipment)
            print("------------------------------")
            print()

        return

    print("Equipment not found. Please check the equipment ID.")   

# Checking for linked maintenance records before allowing equipment deletion
@cancellable
def delete_equipment():
    equipment_id = operation_input("Enter the equipment ID you want to delete: ").strip()
    equipment = find_record(equipment_list, equipment_id)
    if equipment is not None:
        print("Equipment found!")
        display_equipment(equipment)
        print("------------------------------")
        print()

        # Keeping track of work orders, schedules and history linked to the equipment
        has_work_order = False
        has_maintenance_schedule = False
        has_maintenance_history = False

        for work_order in work_order_list:
            if work_order["equipment_id"].casefold() == equipment["id"].casefold():
                has_work_order = True
                break

        for schedule in maintenance_schedule_list:
            if schedule["equipment_id"].casefold() == equipment["id"].casefold():
                has_maintenance_schedule = True
                break

        for history in maintenance_history_list:
            if history["equipment_id"].casefold() == equipment["id"].casefold():
                has_maintenance_history = True
                break

        # Preventing equipment deletion when linked maintenance records exist
        if has_work_order or has_maintenance_schedule or has_maintenance_history:
            print("This equipment cannot be deleted because:")
            if has_work_order:
                print("- It has an existing work order.")
            if has_maintenance_schedule:
                print("- It has an existing maintenance schedule.")
            if has_maintenance_history:
                print("- It has an existing maintenance history.")
            return

        # Asking for confirmation before deleting the equipment
        confirmation = operation_input("Are you sure you want to delete this equipment? (yes/no): ")
        if confirmation.strip().lower() == "yes":
            equipment_list.remove(equipment)
            save_data("equipment_data.json", equipment_list)
            print("Equipment deleted successfully!")
        else:
            print("Deletion canceled.")

        return

    print("Equipment not found. Please check the equipment ID.")

# Creating a work order for equipment that needs maintenance
@cancellable
def create_work_order():
    # Generating the next work order ID without changing the counter until saving
    work_order_number, work_order_id = generate_id(id_counters, "last_work_order_id", "WO")
    print("Generated Work Order ID:", work_order_id)
    
    # Getting the fault description, registered equipment and priority
    fault_description = required_text(
        "Enter fault description: ",
        "Fault description cannot be empty. Please try again."
    )

    equipment = registered_equipment(
        "Enter equipment ID for the work order: "
    )
    equipment_id = equipment["id"].upper()

    priority = valid_option(
        "Enter maintenance priority (Low/Medium/High): ",
        ["Low", "Medium", "High"],
        "Invalid priority. Please enter Low, Medium, or High."
    )

    # Setting the initial work order status to Pending
    status = "Pending"

    work_order = {
        "id": work_order_id,
        "fault_description": fault_description,
        "equipment_id": equipment_id,
        "priority": priority,
        "status": status
    }
    
    # Confirming and saving the new work order and its ID counter
    if not confirm_save(work_order):
        return

    id_counters["last_work_order_id"] = work_order_number
    work_order_list.append(work_order)
    save_data("work_orders.json", work_order_list)
    save_data("id_counters.json", id_counters)

# Displaying work order details without repeating the same code
def display_work_order(work_order):
    print("------------------------------")
    print("Work Order ID:", work_order["id"])
    print("Equipment ID:", work_order["equipment_id"])
    print("Fault Description:", work_order["fault_description"])
    print("Priority:", work_order["priority"])
    print("Status:", work_order["status"])
    
# Displaying all saved work order records
def view_work_orders():
    # Showing a message when no work order records exist
    if not work_order_list:
        print("No work order records found.")
        return
    print("\nWork Order Records:")

    # Displaying the saved details of each work order record
    for work_order in work_order_list:
        display_work_order(work_order)
    print("------------------------------")
    print()

# Searching for a work order using its ID
@cancellable
def search_work_order():
    search_id = operation_input("Enter work order ID to search: ").strip()

    # Finding the work order using the shared search function
    work_order = find_record(work_order_list, search_id)
    if work_order is not None:
        print("Work order found!")
        display_work_order(work_order)
        print("------------------------------")
        print()
    else:
        print("Work order not found. Please check the work order ID.")

# Automatically creating maintenance history when a work order is completed
def create_automatic_maintenance_history(work_order):
    # Checking for existing linked history to avoid duplicate records
    for history in maintenance_history_list:
        if (history.get("work_order_id") or "").casefold() == work_order["id"].casefold():
            print("Maintenance history already exists for this work order.")
            return

    # Generating a new maintenance history ID
    history_number, history_id = generate_id(id_counters, "last_history_id", "MH")
    id_counters["last_history_id"] = history_number

    # Creating the history record using details from the completed work order
    maintenance_record = {
        "id": history_id,
        "work_order_id": work_order["id"],
        "equipment_id": work_order["equipment_id"].upper(),
        "maintenance_date": datetime.today().strftime("%Y-%m-%d"),
        "work_performed": "",
        "parts_replaced": "",
        "fault_description": work_order["fault_description"],
        "maintenance_cost_currency": None,
        "maintenance_cost": None
    }

    # Saving the history record and the last used history ID
    maintenance_history_list.append(maintenance_record)
    save_data("maintenance_history.json", maintenance_history_list)
    save_data("id_counters.json", id_counters)
    print("Maintenance history automatically created!")
    print("History ID:", history_id)
    print("Open Update Maintenance History to enter work performed, parts replaced, maintenance cost and currency.")

# Updating work order details before saving the changes
@cancellable
def update_work_order():
    work_order_id = operation_input("Enter the work order ID you want to update: ").strip()
    work_order = find_record(work_order_list, work_order_id)
    if work_order is not None:
        print("Work order found!")
        display_work_order(work_order)
        print("------------------------------")
        print()

        # Checking whether the work order already has linked maintenance history
        has_history = any(
            isinstance(history.get("work_order_id"), str)
            and history["work_order_id"].casefold() == work_order["id"].casefold()
            for history in maintenance_history_list
        )

        # Preventing changes to completed work orders with linked history
        if work_order["status"].casefold() == "completed" and has_history:
            print(
                "This completed work order has linked maintenance "
                "history and cannot be updated."
            )
            return

        # Using a copy to keep the original work order unchanged until saving
        updated_order = work_order.copy()

        while True:
            print("\nWhat would you like to update?")
            print("1. Fault Description")
            print("2. Equipment ID")
            print("3. Maintenance Priority")
            print("4. Status")
            print("5. Save Changes")
            print("6. Cancel")

            choice = operation_input("Enter your choice: ").strip()
            if choice == "1":
                # Checking that the fault description is not empty
                updated_order["fault_description"] = required_text(
                    "Enter new fault description: ",
                    "Fault description cannot be empty."
                )

            elif choice == "2":
                # Checking that the new equipment is registered
                equipment = registered_equipment("Enter new equipment ID: ")
                updated_order["equipment_id"] = equipment["id"].upper()

            elif choice == "3":
                # Checking the new maintenance priority
                updated_order["priority"] = valid_option(
                    "Enter new priority (Low/Medium/High): ",
                    ["Low", "Medium", "High"],
                    "Invalid priority."
                )

            elif choice == "4":
                # Checking the new work order status
                updated_order["status"] = valid_option(
                    "Enter new status (Pending/In Progress/Completed): ",
                    ["Pending", "In Progress", "Completed"],
                    "Invalid status."
                )

            elif choice == "5":
                # Checking whether the status is changing to Completed before saving
                completing_order = (
                    updated_order["status"] == "Completed"
                    and work_order["status"].casefold() != "completed"
                )

                work_order.update(updated_order)
                save_data("work_orders.json", work_order_list)

                # Creating maintenance history after saving the completed work order
                if completing_order:
                    create_automatic_maintenance_history(work_order)

                print("Work order updated successfully!")
                return

            elif choice == "6":
                # Discarding changes without modifying the original work order
                print("Update canceled. No changes were saved.")
                return

            else:
                print("Invalid choice. Please select 1 to 6.")

            print("\nCurrent changes:")
            display_work_order(updated_order)
            print("------------------------------")
            print()

        return

    print("Work order not found. Please check the work order ID.")

# Deleting work orders only when they have no linked maintenance history
@cancellable
def delete_work_order():
    work_order_id = operation_input("Enter the work order ID you want to delete: ").strip()
    work_order = find_record(work_order_list, work_order_id)
    if work_order is not None:
        print("Work order found!")

        # Preventing deletion when linked maintenance history exists
        for history in maintenance_history_list:
            linked_id = history.get("work_order_id")
            if isinstance(linked_id, str) and linked_id.casefold() == work_order["id"].casefold():
                print("Cannot delete this work order because it has linked maintenance history.")
                return
        display_work_order(work_order)
        print("------------------------------")
        print()
        
        # Asking for confirmation before deleting the work order
        confirmation = operation_input("Are you sure you want to delete this work order? (yes/no): ")

        if confirmation.strip().lower() == "yes":
            work_order_list.remove(work_order)
            save_data("work_orders.json", work_order_list)
            print("Work order deleted successfully!")
        else:
            print("Deletion canceled.")
        return

    print("Work order not found. Please check the work order ID.")

# Creating a schedule for equipment that needs regular maintenance
@cancellable
def create_maintenance_schedule():
    # Generating the next schedule ID without changing the counter until saving
    schedule_number, schedule_id = generate_id(id_counters, "last_schedule_id", "MS")
    print("Generated Maintenance Schedule ID:", schedule_id)

    # Checking that the equipment is registered before scheduling maintenance
    equipment = registered_equipment(
        "Enter equipment ID for maintenance: "
    )
    equipment_id = equipment["id"].upper()
    print("Equipment Name:", equipment["name"])

    # Making sure the maintenance task is not left empty
    maintenance_task = required_text(
        "Enter maintenance task: ",
        "Maintenance task cannot be empty. Please try again."
    )

    # Using my shared date function to accept and check different date formats
    while True:
        last_maintenance_date = operation_input(
            "Enter last maintenance date (e.g. 19/11/2026 or 2026-11-19): "
        ).strip()

        date = parse_date(last_maintenance_date)
        if date is None:
            print("Invalid date. Please enter a valid date.")
            continue
        last_maintenance_date = date.strftime("%Y-%m-%d")
        break

    # Getting the maintenance interval and unit
    interval_unit = select_interval_unit()
    maintenance_interval = positive_interval(interval_unit)

    # Using my shared calculation function to determine the next maintenance date
    next_maintenance_date = calculate_next_maintenance_date(
        last_maintenance_date,
        maintenance_interval,
        interval_unit
    )

    # Storing the maintenance schedule details in a dictionary
    maintenance_schedule = {
        "id": schedule_id,
        "equipment_id": equipment_id,
        "maintenance_task": maintenance_task,
        "last_maintenance_date": last_maintenance_date,
        "maintenance_interval": maintenance_interval,
        "interval_unit": interval_unit,
        "next_maintenance_date": next_maintenance_date
    }

    # Confirming and saving the schedule and its ID counter
    if not confirm_save(maintenance_schedule):
        return

    id_counters["last_schedule_id"] = schedule_number
    maintenance_schedule_list.append(maintenance_schedule)
    save_data("maintenance_schedule.json", maintenance_schedule_list)
    save_data("id_counters.json", id_counters)
    print("Maintenance schedule created successfully!")
    print("Next maintenance date:", next_maintenance_date)

# Displaying maintenance schedule details without repeating the same code
def display_maintenance_schedule(schedule, show_status=True):
    print("------------------------------")
    print("Schedule ID:", schedule["id"])
    print("Equipment ID:", schedule["equipment_id"])
    print("Maintenance Task:", schedule["maintenance_task"])
    print("Last Maintenance Date:", schedule["last_maintenance_date"])

    # Displaying singular or plural maintenance interval units
    interval = schedule["maintenance_interval"]
    unit = schedule["interval_unit"]
    if interval == 1:
        unit = unit.rstrip("s")

    print("Maintenance Interval:", interval, unit)

    # Displaying the next maintenance date and status when required
    if show_status:
        print("Next Maintenance Date:", schedule["next_maintenance_date"])
        print("Maintenance Status:", check_maintenance_status(schedule["next_maintenance_date"]))

# Displaying all saved maintenance schedules
def view_maintenance_schedules():
    # Showing a message when no maintenance schedules exist
    if not maintenance_schedule_list:
        print("No maintenance schedules found.")
        return
    print("\nMaintenance Schedule Records:")

    # Displaying the saved details of each maintenance schedule
    for schedule in maintenance_schedule_list:
        display_maintenance_schedule(schedule)
    print("------------------------------")
    print()

# Searching for a maintenance schedule using its ID
@cancellable
def search_maintenance_schedule():
    search_id = operation_input("Enter maintenance schedule ID to search: ").strip()

    # Finding the schedule using the shared search function
    schedule = find_record(maintenance_schedule_list, search_id)
    if schedule is not None:
        print("Maintenance schedule found!")
        display_maintenance_schedule(schedule)
        print("------------------------------")
        print()
    else:
        print("Maintenance schedule not found. Please check the schedule ID.")

# Updating maintenance schedule details before saving the changes
@cancellable
def update_maintenance_schedule():
    schedule_id = operation_input("Enter maintenance schedule ID to update: ").strip()
    schedule = find_record(maintenance_schedule_list, schedule_id)
    if schedule is not None:
        print("Maintenance schedule found!")
        display_maintenance_schedule(schedule)
        print("------------------------------")
        print()

        # Using a copy to keep the original schedule unchanged until saving
        updated_schedule = schedule.copy()

        while True:
            print("\nWhat would you like to update?")
            print("1. Maintenance Task")
            print("2. Last Maintenance Date")
            print("3. Maintenance Interval and Unit")
            print("4. Save Changes")
            print("5. Cancel")

            choice = operation_input("Enter your choice: ").strip()

            if choice == "1":
                # Checking that the new maintenance task is not empty
                updated_schedule["maintenance_task"] = required_text(
                    "Enter new maintenance task: ",
                    "Maintenance task cannot be empty."
                )

            elif choice == "2":
                # Using my shared date function to check the new maintenance date
                while True:
                    new_date = operation_input(
                        "Enter new last maintenance date: "
                    ).strip()

                    parsed_date = parse_date(new_date)

                    if parsed_date is None:
                        print("Invalid date. Please try again.")
                        continue

                    updated_schedule["last_maintenance_date"] = (
                        parsed_date.strftime("%Y-%m-%d")
                    )
                    break

            elif choice == "3":
                # Getting the new maintenance interval and unit
                interval_unit = select_interval_unit()
                new_interval = positive_interval(interval_unit)
                updated_schedule["maintenance_interval"] = new_interval
                updated_schedule["interval_unit"] = interval_unit

            elif choice == "4":
                # Using my shared calculation function to update the next maintenance date
                updated_schedule["next_maintenance_date"] = (
                    calculate_next_maintenance_date(
                        updated_schedule["last_maintenance_date"],
                        updated_schedule["maintenance_interval"],
                        updated_schedule["interval_unit"]
                    )
                )

                # Saving the updated maintenance schedule to JSON
                schedule.update(updated_schedule)
                save_data("maintenance_schedule.json", maintenance_schedule_list)
                print("Maintenance schedule updated successfully!")
                print(
                    "Next maintenance date:",
                    schedule["next_maintenance_date"]
                )
                return

            elif choice == "5":
                # Discarding changes without modifying the original schedule
                print("Update canceled. No changes were saved.")
                return

            else:
                print("Invalid choice. Please select 1 to 5.")

            print("\nCurrent changes:")
            display_maintenance_schedule(updated_schedule, show_status=False)
            print("------------------------------")
            print()
        return

    print("Maintenance schedule not found. Please check the schedule ID.")

# Deleting a maintenance schedule after confirmation
@cancellable
def delete_maintenance_schedule():
    schedule_id = operation_input("Enter maintenance schedule ID to delete: ").strip()
    found = False

    schedule = find_record(maintenance_schedule_list, schedule_id)
    if schedule is not None:
        found = True
        print("Maintenance schedule found!")
        display_maintenance_schedule(schedule)
        print("------------------------------")
        print()

        # Asking for confirmation before removing the schedule from the saved records
        confirmation = operation_input("Are you sure you want to delete this maintenance schedule? (yes/no): ").strip().lower()

        if confirmation == "yes":
            maintenance_schedule_list.remove(schedule)
            save_data("maintenance_schedule.json", maintenance_schedule_list)
            print("Maintenance schedule deleted successfully!")

        else:
            print("Deletion canceled.")
        return

    if not found:
        print("Maintenance schedule not found. Please check the schedule ID.")

# Displaying maintenance history details without repeating the same code
def display_maintenance_history(history):
    print("------------------------------")
    print("History ID:", history["id"])
    print("Work Order ID:", history.get("work_order_id") or "null")
    print("Equipment ID:", history["equipment_id"])
    print("Maintenance Date:", history["maintenance_date"])
    print("Fault Description:", history.get("fault_description") or "null")
    print("Work Performed:", history.get("work_performed") or "null")
    print("Parts Replaced:", history.get("parts_replaced") or "null")

    currency = history.get("maintenance_cost_currency")
    cost = history.get("maintenance_cost")

    # Displaying missing costs as null rather than zero
    if cost is None:
        print("Maintenance Cost: null")
    elif not currency:
        print("Maintenance Cost:", cost, "(null)")
    else:
        print("Maintenance Cost:", cost, currency)

# Displaying all saved maintenance history records
def view_maintenance_history():
    # Showing a message when no maintenance history records exist
    if not maintenance_history_list:
        print("No maintenance history records found.")
        return
    print("\nMaintenance History Records:")

    # Displaying the saved details of each maintenance history record
    for history in maintenance_history_list:
        display_maintenance_history(history)
    print("------------------------------")
    print()

# Searching for a maintenance history record using its ID
@cancellable
def search_maintenance_history():
    history_id = operation_input("Enter maintenance history ID to search: ").strip()
    history = find_record(maintenance_history_list, history_id)
    if history is not None:
        print("Maintenance history found!")
        display_maintenance_history(history)
        print("------------------------------")
        print()
        return
    print("Maintenance history not found. Please check the history ID.")

# Updating maintenance history details before saving the changes
@cancellable
def update_maintenance_history():
    history_id = operation_input("Enter maintenance history ID to update: ").strip()
    history = find_record(maintenance_history_list, history_id)
    if history is not None:
        print("Maintenance history found!")
        display_maintenance_history(history)
        print("------------------------------")
        print()

        # Using a copy to keep the original history record unchanged until saving
        updated_history = history.copy()

        while True:
            print("\nWhat would you like to update?")
            print("1. Maintenance Date")
            print("2. Fault Description")
            print("3. Work Performed")
            print("4. Parts Replaced")
            print("5. Maintenance Cost Currency")
            print("6. Maintenance Cost")
            print("7. Save Changes")
            print("8. Cancel")

            choice = operation_input("Enter your choice: ").strip()
            if choice == "1":
                # Using my shared date function to check the entered date
                while True:
                    new_date = operation_input(
                        "Enter new maintenance date: "
                    ).strip()

                    parsed_date = parse_date(new_date)

                    if parsed_date is None:
                        print("Invalid date. Please try again.")
                        continue
                    updated_history["maintenance_date"] = (
                        parsed_date.strftime("%Y-%m-%d")
                    )
                    break

            elif choice == "2":
                # Allowing the fault description to be left empty
                updated_history["fault_description"] = operation_input(
                    "Enter fault description (press Enter if none): "
                ).strip()

            elif choice == "3":
                # Checking that the work description is not empty
                updated_history["work_performed"] = required_text(
                    "Enter work performed: ",
                    "Work description cannot be empty."
                )

            elif choice == "4":
                # Allowing the parts replaced field to be left empty
                updated_history["parts_replaced"] = operation_input(
                    "Enter parts replaced (press Enter if none): "
                ).strip()

            elif choice == "5":
                # Providing GBP, USD or NGN as maintenance cost currency options
                while True:
                    print("\nSelect maintenance cost currency:")
                    print("1. GBP (£)")
                    print("2. USD ($)")
                    print("3. NGN (₦)")

                    currency_choice = operation_input("Enter your choice: ").strip()
                    currencies = {
                        "1": "GBP",
                        "2": "USD",
                        "3": "NGN"
                    }

                    if currency_choice in currencies:
                        updated_history["maintenance_cost_currency"] = (
                            currencies[currency_choice]
                        )
                        break

                    print("Invalid currency. Please select 1, 2 or 3.")

            elif choice == "6":
                currency = updated_history.get(
                    "maintenance_cost_currency"
                )

                # Checking that a currency has been selected before entering the cost
                if currency is None:
                    print("Please select a maintenance cost currency first.")
                    continue

                while True:
                    new_cost = operation_input(
                        f"Enter new maintenance cost ({currency}): "
                    ).strip()

                    try:
                        new_cost = float(new_cost)

                        if new_cost < 0:
                            print("Maintenance cost cannot be negative.")
                            continue

                        updated_history["maintenance_cost"] = new_cost
                        break

                    except ValueError:
                        print("Invalid cost. Please enter a number.")

            elif choice == "7":
                # Saving maintenance history changes only when Save Changes is selected
                history.update(updated_history)
                save_data("maintenance_history.json", maintenance_history_list)
                print("Maintenance history updated successfully!")
                return

            elif choice == "8":
                # Leaving the original history record unchanged when canceled
                print("Update canceled. No changes were saved.")
                return

            else:
                print("Invalid choice. Please select 1 to 8.")
            print("\nCurrent changes:")
            display_maintenance_history(updated_history)
            print("------------------------------")
            print()

        return

    print("Maintenance history not found. Please check the history ID.")
    
# Deleting maintenance history records that are not linked to completed work orders
@cancellable
def delete_maintenance_history():
    history_id = operation_input(
        "Enter maintenance history ID to delete: "
    ).strip()

    history = find_record(maintenance_history_list, history_id)
    if history is not None:
        print("Maintenance history found!")
        display_maintenance_history(history)
        print("------------------------------")
        print()

        # Checking the work order ID linked to the history record
        work_order_id = history.get("work_order_id")

        # Preventing deletion of history linked to a completed work order
        if work_order_id and str(work_order_id).lower() != "null":
            for work_order in work_order_list:
                if work_order["id"].casefold() == work_order_id.casefold():
                    if work_order["status"].casefold() == "completed":
                        print(
                            "This maintenance history cannot be deleted "
                            "because it is linked to a completed work order."
                        )
                        return

        # Asking for a valid yes or no response before deleting the record
        while True:
            confirmation = operation_input(
                "Are you sure you want to delete this maintenance history? (yes/no): "
            ).strip().lower()

            if confirmation == "yes":
                maintenance_history_list.remove(history)
                save_data("maintenance_history.json", maintenance_history_list)
                print("Maintenance history deleted successfully!")
                return

            elif confirmation == "no":
                print("Deletion canceled.")
                return

            else:
                print("Invalid response. Please enter yes or no.")
    print("Maintenance history not found. Please check the history ID.")

# Providing the main menu for accessing the application features
def main_menu():
    choice = ""

    # Displaying the menu until the user chooses to exit
    while choice != "20":
        print("Welcome to the Equipment Management System")
        print("1. View Equipment List")
        print("2. Add New Equipment")
        print("3. Search Equipment")
        print("4. Update Equipment Details")
        print("5. Delete Equipment")
        print("6. Create Work Order")
        print("7. View Work Orders")
        print("8. Search Work Order")
        print("9. Update Work Order")
        print("10. Delete Work Order")
        print("11. Create Maintenance Schedule")
        print("12. View Maintenance Schedules")
        print("13. Search Maintenance Schedule")
        print("14. Update Maintenance Schedule")
        print("15. Delete Maintenance Schedule")
        print("16. View Maintenance History")
        print("17. Search Maintenance History")
        print("18. Update Maintenance History")
        print("19. Delete Maintenance History")
        print("20. Exit")

        choice = input("Enter your choice: ")

        # Running the function that matches the selected menu option
        if choice == "1":
            view_equipment()
        elif choice == "2":
            add_new_equipment()
        elif choice == "3":
            search_equipment()
        elif choice == "4":
            update_equipment_details()
        elif choice == "5":
            delete_equipment()
        elif choice == "6":
            create_work_order()
        elif choice == "7":
            view_work_orders()
        elif choice == "8":
            search_work_order()
        elif choice == "9":
            update_work_order()
        elif choice == "10":
            delete_work_order()
        elif choice == "11":
            create_maintenance_schedule()
        elif choice == "12":
            view_maintenance_schedules()
        elif choice == "13":
            search_maintenance_schedule()
        elif choice == "14":
            update_maintenance_schedule()
        elif choice == "15":
            delete_maintenance_schedule()
        elif choice == "16":
            view_maintenance_history()
        elif choice == "17":
            search_maintenance_history()
        elif choice == "18":
            update_maintenance_history()
        elif choice == "19":
            delete_maintenance_history()
        elif choice == "20":
            print("Exiting the program. Goodbye!")
            break
        else:
            print("Invalid choice. Please try again.")

# Starting the program with the main menu
main_menu()  