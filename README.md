# Mechanical Maintenance Management System

## Project Overview

The Mechanical Maintenance Management System is a Python application developed to manage industrial equipment, maintenance work orders, preventive maintenance schedules and maintenance history.

The project was developed as part of the CSC-44102 Foundations of Programming and Software Engineering module at Keele University.

The application provides two versions:

- Command-Line Interface (CLI)
- Graphical User Interface (GUI) using Tkinter

Both versions use the same JSON files and share common functions through the maintenance_core.py module.

## Application Features

### 1. Equipment Management

- Register, view, search, update and delete equipment records.
- Automatically generate equipment IDs.
- Record equipment name, type, location, temperature, vibration and operating hours.
- Allow unavailable equipment readings to remain empty.
- Prevent deletion of equipment with linked maintenance records.

### 2. Maintenance Work Orders

- Create work orders for registered equipment.
- Record equipment faults and assign priority levels.
- Track status as Pending, In Progress or Completed.
- View, search, update and delete work orders.
- Automatically create maintenance history when a work order is completed.
- Protect completed work orders with linked maintenance history from updates and deletion.

### 3. Preventive Maintenance Scheduling

- Create, view, search, update and delete maintenance schedules.
- Set maintenance intervals in days, months or years.
- Automatically calculate the next maintenance date.
- Identify maintenance tasks as Upcoming, Due Today or Overdue.

### 4. Maintenance History

- View, search and update maintenance records.
- Record maintenance dates, faults, work performed and parts replaced.
- Record maintenance costs in GBP, USD or NGN.
- Delete maintenance history records where permitted.
- Protect records linked to completed work orders from deletion.

### 5. Data Storage and Input Validation

- Automatically save confirmed changes to JSON files.
- Retain records after restarting the application.
- Generate unique record IDs.
- Support case-insensitive ID searches.
- Validate required fields, numerical inputs, dates and available options.
- Allow cancellation without saving unwanted changes.

## Technologies and Libraries Used

- Python - Application development.
- json - Data storage and retrieval.
- tkinter, ttk and messagebox - Graphical interface and user interaction.
- datetime and timedelta - Date handling and maintenance calculations.
- python-dateutil - Monthly and yearly maintenance intervals.
- Visual Studio Code - Development and testing.
- Git and GitHub - Version control and repository management.

## Installation Requirements

Ensure the following are available:

- Python 3
- pip
- Tkinter
- Git (if cloning the repository)

Tkinter is included with most standard Python installations.

### Step 1: Clone the Repository

```bash
git clone https://github.com/MissFavvy/Mechanical_Maintenance_App.git
```

### Step 2: Open the Project Directory

```bash
cd Mechanical_Maintenance_App
```

### Step 3: Install the Required Dependency

```bash
python -m pip install -r requirements.txt
```

Alternatively, on Windows:

```bash
py -m pip install -r requirements.txt
```

The requirements.txt file contains python-dateutil, which is required for maintenance date calculations.

## Running the Application

Run the following commands from the project directory.

### Command-Line Interface (CLI)

```bash
python main.py
```

Alternatively, on Windows:

```bash
py main.py
```

The CLI displays a numbered menu containing 20 options. Enter the number corresponding to the required operation.

Type cancel during an operation to cancel unwanted changes. Select option 20 to exit.

### Graphical User Interface (GUI)

```bash
python gui.py
```

Alternatively, on Windows:

```bash
py gui.py
```

The dashboard provides access to four sections:

- Equipment Management
- Maintenance Work Orders
- Preventive Maintenance Scheduling
- Maintenance History

Users interact with the application through buttons, input fields, selection menus and tables.

Run one version at a time to avoid conflicting changes to the shared JSON files.

## Project File Structure

```text
Mechanical_Maintenance_App/
│
├── main.py
├── gui.py
├── maintenance_core.py
├── equipment_data.json
├── work_orders.json
├── maintenance_schedule.json
├── maintenance_history.json
├── id_counters.json
├── requirements.txt
├── .gitignore
└── README.md
```

| File | Description |
| --- | --- |
| main.py | Command-line interface. |
| gui.py | Graphical user interface. |
| maintenance_core.py | Shared functions for data storage, record searches, ID generation and maintenance date calculations. |
| equipment_data.json | Registered equipment records. |
| work_orders.json | Maintenance work orders. |
| maintenance_schedule.json | Preventive maintenance schedules. |
| maintenance_history.json | Completed maintenance records and costs. |
| id_counters.json | Tracks generated record IDs. |
| requirements.txt | External Python dependency. |
| .gitignore | Excludes specified unnecessary files from version control. |
| README.md | Project documentation. |

## Data Storage

Both interfaces access the same JSON files. Confirmed changes are saved and retrieved when the application restarts.

The id_counters.json file keeps track of generated IDs to prevent duplicate IDs and the reuse of deleted record IDs.

## Testing

Both versions were manually tested for functionality, input validation, record protection, data persistence and compatibility between interfaces.

All three Python files passed the compilation check:

```bash
python -m py_compile main.py gui.py maintenance_core.py
```

An automated test suite was not implemented.

## Version Control

Git and GitHub were used throughout development to track changes. Separate branches and pull requests were used for application development, GUI improvements and shared core refactoring.

## Sample Data Disclaimer

The equipment types reflect those commonly found in industrial environments. However, all equipment details, operating readings, maintenance records and costs are fictional and were created for development, testing and demonstration purposes.

The data was not obtained from any company and contains no confidential company information.

## GenAI Acknowledgement

I acknowledge the use of ChatGPT (GPT-6.2, OpenAI, https://chatgpt.com/) to assist with writing, updating and structuring this README and providing guidance on Git and GitHub.