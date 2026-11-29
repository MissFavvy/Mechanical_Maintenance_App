# GenAI Acknowledgement:
# ChatGPT (OpenAI, https://chatgpt.com/) was used to review the code blocks.

# Imported these libraries to load and save records, validate dates and calculate the next maintenance date
import json
from datetime import datetime, timedelta
from dateutil.relativedelta import relativedelta

# Loading saved records from a JSON file
def load_data(filename):
    with open(filename, "r") as file:
        return json.load(file)

# Saving updated records to a JSON file
def save_data(filename, data):
    with open(filename, "w") as file:
        json.dump(data, file, indent=4)

# Finding a record by its ID regardless of letter case
def find_record(records, record_id):
    for record in records:
        if record["id"].casefold() == record_id.casefold():
            return record
    return None

# Generating the next record ID without changing the saved counter
def generate_id(id_counters, counter_key, prefix):
    record_number = id_counters[counter_key] + 1
    record_id = f"{prefix}{record_number:03d}"
    return record_number, record_id

# Checking different date formats and returning a valid date
def parse_date(date_value):
    date_formats = [
        "%Y-%m-%d", "%d-%m-%Y", "%m-%d-%Y",
        "%Y/%m/%d", "%d/%m/%Y", "%m/%d/%Y"
    ]

    for date_format in date_formats:
        try:
            return datetime.strptime(date_value, date_format)
        except ValueError:
            continue

    return None

# Calculating the next maintenance date using the selected interval and unit
def calculate_next_maintenance_date(last_maintenance_date, maintenance_interval, interval_unit):
    last_date = datetime.strptime(last_maintenance_date, "%Y-%m-%d")

    if interval_unit == "Days":
        next_date = last_date + timedelta(days=maintenance_interval)

    elif interval_unit == "Months":
        next_date = last_date + relativedelta(months=maintenance_interval)

    elif interval_unit == "Years":
        next_date = last_date + relativedelta(years=maintenance_interval)

    return next_date.strftime("%Y-%m-%d")


# Comparing the next maintenance date with today's date to determine its status
def check_maintenance_status(next_maintenance_date):
    today = datetime.today().date()
    next_date = datetime.strptime(next_maintenance_date, "%Y-%m-%d").date()

    if next_date < today:
        return "Overdue"

    elif next_date == today:
        return "Due Today"

    else:
        return "Upcoming"