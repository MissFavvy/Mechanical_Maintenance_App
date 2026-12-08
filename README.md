## GenAI Acknowledgement

I acknowledge the use of ChatGPT (OpenAI) to help draft and revise parts of this README.

# Mechanical Maintenance Management System

A terminal application for tracking mechanical equipment, fault reports, recurring maintenance, and completed work. The application uses Django to manage records in a local SQLite database. A separate scheduler advances recurring maintenance and updates due dates and statuses in the background.

## Main menu

| Option | Menu | What you can do |
| --- | --- | --- |
| `1` | Equipment Management | Add, edit, list, view, and delete equipment records. Record location, temperature, vibration, and operating hours. |
| `2` | Work Order | Report a fault against an equipment record, assign a priority, and update the work order's status. |
| `3` | Maintenance Scheduling | Set up recurring maintenance tasks and record when scheduled work is complete. |
| `4` | Maintenance History | List, view, update, and delete history entries. Record work performed, parts replaced, cost, and currency. |
| `5` | Exit System | Close the CLI. |

## Getting started

### Requirements

- Python 3.13 or later. The repository's `.python-version` selects Python 3.13.
- `uv` to install the dependencies recorded in `uv.lock` and run the project in its local virtual environment.

### Install and run

Open a terminal in the repository folder. These commands work in PowerShell and in macOS or Linux shells.

```sh
uv sync --locked
uv run python manage.py migrate
uv run python main_cli.py
```

`uv sync --locked` installs the project's locked dependencies. `migrate` creates `db.sqlite3` on a fresh checkout and applies any pending schema changes to an existing database. The CLI and scheduler share this local database, which Git ignores. Launch the CLI again with `uv run python main_cli.py` after setup.

To start the background scheduler, open a second terminal in the same folder and run the following command.

```sh
uv run python schedular.py
```

The scheduler first checks after 60 seconds and repeats every 60 seconds while the terminal process runs. Press `Ctrl+C` in that terminal to stop it.

## Using the CLI

Enter the number next to a menu option. When a prompt shows a current value in square brackets, press Enter to keep it. Use the relevant list option to find a record's numeric ID. Enter dates in `YYYY-MM-DD` format.

### Register equipment

1. Open **Equipment Management** and choose **Add Equipment**.
2. Enter the equipment name, type, and location. Leave the temperature, vibration, or operating hours blank if the readings are unavailable.
3. Use **List Equipments** to find the new equipment ID. You will use that ID when creating a work order or maintenance schedule.

### Create and complete a work order

1. Open **Work Order** and choose **Create Work Order**. Enter the equipment ID, a fault description, and `high`, `medium`, or `low` for the priority. The order starts as `pending`.
2. Use **List Work Orders** to find the work order ID. Choose **Update Work Order** to change its details or record progress with `in progress`.
3. When the work is finished, enter `completed` in lowercase at the status prompt. The CLI creates a maintenance history entry for that work order using today's date and the existing fault description. Each successful update with `completed` creates an entry.
4. Open **Maintenance History** and choose **List Maintenance Histories** to find the history ID. Use **Get Maintenance History Details** to see the linked work order, or **Update Maintenance History** to enter the actual work performed, parts replaced, and cost.

### Create a recurring maintenance schedule

1. Open **Maintenance Scheduling** and choose **Create Maintenance Schedule**.
2. Enter the equipment ID, the task, and the last maintenance date.
3. Enter an interval unit (`days`, `weeks`, `months`, or `years`) and a positive whole-number interval.
4. Enter the first next maintenance date and its current status. For a four-week interval, enter `weeks` and `4`, then set the first next date 28 days after the last maintenance date.

| Schedule status | When to use it |
| --- | --- |
| `upcoming` | The next maintenance date is in the future. |
| `due` | The next maintenance date is today. |
| `overdue` | The next maintenance date has passed. |

### Record scheduled maintenance and advance the next date

1. With the scheduler running, open **Maintenance Scheduling** and choose **Update Maintenance Schedule**.
2. Enter the schedule ID. Press Enter to keep the existing values, then answer `yes` at the maintenance completion prompt.
3. On its next pass, the scheduler sets the last maintenance date to the processing date, calculates the next date from the interval, sets the status to `upcoming`, and clears the completion flag for the next cycle.
4. Use **Get Maintenance Schedule Details** to see the new date. The scheduler also updates `upcoming` or `due` schedules as their deadlines arrive or pass.

For monthly and yearly intervals, the scheduler uses calendar months and years. When the target month has fewer days, it uses that month's last day. For example, one month after January 31, 2026 is February 28, 2026.

Completing a work order records maintenance history. Marking a maintenance schedule complete advances its recurrence through the scheduler. Use the corresponding menu for each action.

## Data model and project layout

Each work order and recurring schedule belongs to an equipment record. Each history entry belongs to a work order. Equipment with linked work orders or schedules and work orders with linked history are protected from deletion.

| File or directory | Role |
| --- | --- |
| [`main_cli.py`](main_cli.py) | Terminal menus, input prompts, and output formatting. |
| [`core.py`](core.py) | Functions for creating, updating, listing, retrieving, and deleting records. |
| [`schedular.py`](schedular.py) | Background recurrence and schedule status updates. |
| [`config/models.py`](config/models.py) | Django models for equipment, work orders, schedules, and history. |
| [`config/migrations/`](config/migrations/) | Versioned database schema changes. |
| [`config/settings.py`](config/settings.py) | Django and SQLite configuration. |
| [`manage.py`](manage.py) | Django management commands. |
| [`pyproject.toml`](pyproject.toml) and [`uv.lock`](uv.lock) | Python requirements and locked dependencies. |

## Verification and troubleshooting

Run these commands from the project folder to check Django's configuration and see which application migrations have been applied.

```sh
uv run python manage.py check
uv run python manage.py showmigrations config
```

| Symptom | What to check |
| --- | --- |
| Django reports a missing table or column. | Run `uv run python manage.py migrate` from the same checkout you use to launch the CLI. |
| A work order was updated but its history entry is missing. | Use `completed` in lowercase in **Update Work Order**, then check **List Maintenance Histories**. |
| A completed schedule still shows the old next date. | Check that `schedular.py` is running from the same project folder, confirm that you answered `yes` at the schedule completion prompt, and wait for the next scheduler pass. |
| The scheduler rejects an interval. | Open the schedule and use a positive whole number with one of the four lowercase interval units. |
| The CLI reports that an ID does not exist. | Use the list option in the same menu and enter the ID for that record type. Equipment, work orders, schedules, and history entries have their own IDs. |
