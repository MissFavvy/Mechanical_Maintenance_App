"""Tkinter desktop interface for the Mechanical Maintenance Management System.

AI acknowledgment: OpenAI ChatGPT assisted with the design, implementation,
and verification of this GUI.
"""

import os
import tkinter as tk
from calendar import monthrange
from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation
from math import isfinite
from tkinter import font, messagebox, ttk
from typing import Callable

import django
from django.db import DatabaseError, transaction

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

import core


APP_TITLE = "Mechanical Maintenance"
AI_ACKNOWLEDGMENT = "OpenAI ChatGPT assisted with the design, implementation, and verification of this GUI."
BACKGROUND = "#f1f4f8"
SURFACE = "#ffffff"
TEXT = "#16243a"
MUTED = "#4d617a"
NAVY = "#16263d"
ACCENT = "#1d52a6"
SELECTION = "#dceaff"
BORDER = "#d4dee9"
INTERVAL_UNITS = ("days", "weeks", "months", "years")
WORK_ORDER_STATUSES = ("pending", "in progress", "completed")
CURRENCIES = ("GBP", "USD", "EUR", "NGN")
SCHEDULE_TIMING = ("last_maintenance_date", "interval", "interval_unit")


@dataclass(frozen=True)
class Field:
    key: str
    label: str
    kind: str = "text"
    required: bool = True
    options: tuple[str, ...] = ()
    max_length: int | None = None

    def parse(self, value, options):
        if self.kind == "check":
            return value
        value = value.strip()
        if not value:
            if self.required:
                raise ValueError(f"Enter {self.label.lower()}.")
            return None
        if self.max_length is not None and len(value) > self.max_length:
            raise ValueError(f"{self.label} must be at most {self.max_length} characters.")
        if self.kind == "equipment":
            return int(value.split(" · ", 1)[0])
        if self.kind == "choice":
            for option in options:
                if value.casefold() == option.casefold():
                    return option
            raise ValueError(f"Choose a value for {self.label.lower()} from the list.")
        if self.kind == "date":
            try:
                parsed = date.fromisoformat(value)
                if parsed.isoformat() == value:
                    return parsed
            except ValueError:
                pass
            raise ValueError(f"Enter {self.label.lower()} as YYYY-MM-DD.")
        if self.kind == "interval":
            try:
                parsed = int(value)
                if parsed > 0:
                    return parsed
            except ValueError:
                pass
            raise ValueError("Enter a positive whole number for the interval.")
        if self.kind == "number":
            try:
                parsed = float(value)
                if isfinite(parsed):
                    return parsed
            except (ValueError, OverflowError):
                pass
            raise ValueError(f"Enter a valid number for {self.label.lower()}.")
        if self.kind == "money":
            try:
                parsed = Decimal(value)
                if parsed.is_finite() and 0 <= parsed < 100_000_000 and parsed.as_tuple().exponent >= -2:
                    return parsed
            except InvalidOperation:
                pass
            raise ValueError("Enter a non-negative cost with up to eight whole digits and two decimal places.")
        return value


@dataclass(frozen=True)
class Section:
    title: str
    singular: str
    headers: tuple[str, ...]
    list_records: Callable
    get_record: Callable
    delete_record: Callable
    fields: tuple[Field, ...]
    create_fields: tuple[Field, ...] = ()
    list_suffix: str = ""


EQUIPMENT_FIELDS = (
    Field("name", "Equipment name", max_length=100),
    Field("equipment_type", "Equipment type", max_length=100),
    Field("location", "Location", max_length=100),
    Field("temperature", "Temperature", "number", required=False),
    Field("vibration", "Vibration", "number", required=False),
    Field("operating_hours", "Operating hours", "number", required=False),
)
EQUIPMENT_PICKER = Field("equipment_id", "Equipment", "equipment")
WORK_ORDER_FIELDS = (
    Field("fault_description", "Fault description", "multiline", max_length=5000),
    Field("priority", "Priority", "choice", options=("high", "medium", "low")),
    Field("status", "Status", "choice", options=WORK_ORDER_STATUSES),
)
SCHEDULE_FIELDS = (
    Field("description", "Maintenance task", "multiline", max_length=5000),
    Field("last_maintenance_date", "Last maintenance date", "date"),
    Field("interval", "Interval", "interval"),
    Field("interval_unit", "Interval unit", "choice", options=INTERVAL_UNITS),
    Field("work_status", "Maintenance work complete", "check", required=False),
)
HISTORY_FIELDS = (
    Field("maintenance_date", "Maintenance date", "date"),
    Field("work_performed", "Work performed", "multiline", max_length=5000),
    Field("parts_replaced", "Parts replaced", "multiline", required=False, max_length=5000),
    Field("currency", "Currency", "choice", options=CURRENCIES),
    Field("cost", "Cost", "money", required=False),
)
COMPLETION_FIELDS = HISTORY_FIELDS[1:]
SECTIONS = {
    "equipment": Section(
        "Equipment", "equipment", ("ID", "Equipment"), core.list_equipments,
        core.get_equipment_details, core.delete_equipment, EQUIPMENT_FIELDS, EQUIPMENT_FIELDS[:3],
    ),
    "orders": Section(
        "Work Orders", "work order", ("ID", "Equipment", "Status"), core.list_work_orders,
        core.get_work_order_details, core.delete_work_order, WORK_ORDER_FIELDS,
        (EQUIPMENT_PICKER, *WORK_ORDER_FIELDS[:2]), "status",
    ),
    "schedules": Section(
        "Schedules", "schedule", ("ID", "Equipment", "Status"), core.list_maintenance_schedules,
        core.get_maintenance_schedule_details, core.delete_maintenance_schedule, SCHEDULE_FIELDS,
        (EQUIPMENT_PICKER, *SCHEDULE_FIELDS[:-1]), "status",
    ),
    "history": Section(
        "Maintenance History", "history entry", ("ID", "Equipment", "Maintenance date"),
        core.list_maintenance_histories, core.get_maintenance_history_details,
        core.delete_maintenance_history, HISTORY_FIELDS, list_suffix="maintenance_date",
    ),
}


def record_rows(section):
    if section is SECTIONS["schedules"]:
        today = date.today()
        for schedule_id, name, next_date in core.list_schedule_dates():
            yield str(schedule_id), name, schedule_status(next_date, today).capitalize()
        return
    for record in section.list_records():
        id_text, _, details = record.partition(" | ")
        record_id = id_text.removeprefix("id-")
        if section.list_suffix:
            name, _, tail = details.rpartition(f" | {section.list_suffix}-")
            yield record_id, name.removeprefix("equipment-"), tail
        else:
            yield record_id, details.removeprefix("name-")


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


def succeeded(result):
    return result.casefold().startswith("successfully ")


def save_record(key, record_id, values, completion=None):
    if key == "equipment":
        if record_id is None:
            return core.add_equipment(**values)
        return core.update_equipment(
            record_id, **values, clear_fields={key for key, value in values.items() if value is None}
        )
    if key == "history":
        values = dict(values)
        if "currency" in values:
            values["currency"] = values["currency"].upper()
        return core.update_maintenance_history(
            record_id, **values, clear_fields={key for key, value in values.items() if value is None}
        )
    if key == "orders":
        if record_id is None:
            return core.create_work_order(**values)
        return save_work_order(record_id, values, completion)
    return save_schedule(record_id, values)


@transaction.atomic
def save_work_order(record_id, values, completion=None):
    completing = values.get("status") == "completed"
    if completing and (not completion or not completion.get("work_performed") or not completion.get("currency")):
        raise ValueError("Enter the work performed and choose a currency before completing the order.")
    result = core.update_work_order(record_id, **values)
    if succeeded(result) and completing:
        history_result = core.create_maintenance_history(
            work_order_id=record_id,
            maintenance_date=date.today(),
            work_performed=completion["work_performed"],
            parts_replaced=completion.get("parts_replaced"),
            currency=completion["currency"].upper(),
            cost=completion.get("cost"),
        )
        if not succeeded(history_result):
            raise ValueError(history_result)
        return f"{result}. Maintenance history created."
    return result


@transaction.atomic
def save_schedule(record_id, values):
    values = dict(values)
    if record_id is None:
        next_date = schedule_date(*(values[key] for key in SCHEDULE_TIMING))
    else:
        previous = core.get_maintenance_schedule_details(record_id)
        if isinstance(previous, str):
            return previous
        next_date = previous["next_maintenance_date"]
        if any(key in values for key in SCHEDULE_TIMING):
            next_date = schedule_date(*(values.get(key, previous[key]) for key in SCHEDULE_TIMING))
            values["next_maintenance_date"] = next_date

    status = schedule_status(next_date, date.today())
    if record_id is None:
        result = core.create_maintenance_schedule(**values, next_maintenance_date=next_date, status=status)
    else:
        result = core.update_maintenance_schedule(record_id, **values, status=status)
    if succeeded(result):
        result = f"{result}. Next maintenance {next_date} ({status})."
    return result


def database_message(error):
    if "no such table" in str(error) or "no such column" in str(error):
        return "The database needs to be set up. Run uv run python manage.py migrate and refresh the window."
    return str(error)


class RecordDialog(tk.Toplevel):
    def __init__(self, app, record_id=None, record=None, equipment=()):
        super().__init__(app.root)
        self.withdraw()
        self.transient(app.root)
        self.app = app
        self.section = app.section
        self.record_id = record_id
        self.record = record or {}
        self.equipment = equipment
        self.variables = {}
        self.inputs = {}
        self.labels = {}
        self.options = {}
        self.fields = self.section.create_fields if record_id is None else self.section.fields
        title = f"{'New' if record_id is None else 'Edit'} {self.section.singular}"
        self.title(title)
        self.configure(background=BACKGROUND)
        self.minsize(505, 1)
        self.resizable(True, False)

        form = ttk.Frame(self, padding=24)
        form.pack(fill="both", expand=True)
        form.columnconfigure(1, weight=1)
        ttk.Label(form, text=title, style="DialogTitle.TLabel").grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 16)
        )
        for row, field in enumerate(self.fields, start=1):
            self.add_field(form, row, field)

        row = len(self.fields) + 1
        if app.key == "orders" and record_id is not None:
            # Show the history fields only when the order is being completed.
            for field in COMPLETION_FIELDS:
                self.add_field(form, row, field)
                row += 1
            self.variables["status"].trace_add("write", self.toggle_completion_fields)
            self.toggle_completion_fields()

        if app.key == "schedules":
            self.preview = tk.StringVar(self)
            ttk.Label(form, textvariable=self.preview, style="Muted.TLabel", wraplength=440).grid(
                row=row, column=0, columnspan=2, sticky="w", pady=(10, 4)
            )
            for key in SCHEDULE_TIMING:
                self.variables[key].trace_add("write", self.update_preview)
            self.update_preview()
            row += 1
        elif app.key == "equipment" and record_id is None:
            ttk.Label(form, text="Use Edit to add equipment readings after saving.", style="Muted.TLabel").grid(
                row=row, column=0, columnspan=2, sticky="w", pady=(10, 4)
            )
            row += 1

        self.warning = tk.StringVar(self)
        ttk.Label(form, textvariable=self.warning, style="Error.TLabel", wraplength=440).grid(
            row=row, column=0, columnspan=2, sticky="w", pady=(8, 4)
        )
        buttons = ttk.Frame(form)
        buttons.grid(row=row + 1, column=0, columnspan=2, sticky="e", pady=(8, 0))
        ttk.Button(buttons, text="Cancel", command=self.destroy).pack(side="left", padx=(0, 8))
        ttk.Button(buttons, text="Save", command=self.save, style="Primary.TButton").pack(side="left")
        self.bind("<Escape>", lambda event: self.destroy())
        self.bind("<Control-Return>", lambda event: self.save())
        self.update_idletasks()
        x = app.root.winfo_rootx() + (app.root.winfo_width() - self.winfo_reqwidth()) // 2
        y = app.root.winfo_rooty() + (app.root.winfo_height() - self.winfo_reqheight()) // 2
        self.geometry(f"+{max(x, 0)}+{max(y, 0)}")
        self.deiconify()
        self.wait_visibility()
        self.grab_set()
        self.inputs[self.fields[0].key].focus_set()

    def add_field(self, form, row, field):
        value = self.record.get(field.key)
        if self.record_id is None and field.kind == "date":
            value = date.today()
        text = "" if value is None else str(value)
        label = f"{field.label} (YYYY-MM-DD)" if field.kind == "date" else field.label
        self.labels[field.key] = ttk.Label(form, text=label)
        self.labels[field.key].grid(row=row, column=0, sticky="nw", padx=(0, 12), pady=7)
        if field.kind == "multiline":
            widget = tk.Text(form, width=30, height=3, wrap="word", relief="solid", borderwidth=1,
                             highlightthickness=0, font="TkTextFont", foreground=TEXT, undo=True)
            widget.insert("1.0", text)
        elif field.kind == "check":
            variable = tk.BooleanVar(self, value=bool(value))
            self.variables[field.key] = variable
            widget = ttk.Checkbutton(form, text="Advance on the next scheduler pass", variable=variable)
        else:
            variable = tk.StringVar(self, value=text)
            self.variables[field.key] = variable
            if field.kind in ("equipment", "choice"):
                options = self.equipment if field.kind == "equipment" else field.options
                if field.kind == "choice" and text and text not in options:
                    options = (*options, text)
                self.options[field.key] = options
                widget = ttk.Combobox(form, textvariable=variable, values=options, width=24,
                                      state="readonly")
                if field.kind == "equipment" and len(options) == 1:
                    variable.set(options[0])
                elif field.kind == "choice" and text:
                    variable.set(next(option for option in options if option.casefold() == text.casefold()))
            else:
                widget = ttk.Entry(form, textvariable=variable, width=26)
        widget.grid(row=row, column=1, sticky="ew", pady=5)
        self.inputs[field.key] = widget

    def toggle_completion_fields(self, *_):
        completing = self.variables["status"].get() == "completed"
        for field in COMPLETION_FIELDS:
            for widget in (self.labels[field.key], self.inputs[field.key]):
                if completing:
                    widget.grid()
                else:
                    widget.grid_remove()

    def read_field(self, field):
        if field.kind == "multiline":
            value = self.inputs[field.key].get("1.0", "end-1c")
        else:
            value = self.variables[field.key].get()
        return field.parse(value, self.options.get(field.key, ()))

    def update_preview(self, *_):
        try:
            timing = {field.key: self.read_field(field) for field in self.fields if field.key in SCHEDULE_TIMING}
            if self.record and all(timing[key] == self.record[key] for key in timing):
                next_date = self.record["next_maintenance_date"]
            else:
                next_date = schedule_date(*(timing[key] for key in SCHEDULE_TIMING))
            self.preview.set(f"Next maintenance  {next_date}  ·  {schedule_status(next_date, date.today()).capitalize()}")
        except (ValueError, OverflowError):
            self.preview.set("Enter a last maintenance date and interval to calculate the next date.")

    def save(self):
        values = {}
        completion = {}
        fields = self.fields
        if self.app.key == "orders" and self.record_id is not None and self.variables["status"].get() == "completed":
            fields = (*fields, *COMPLETION_FIELDS)
        for field in fields:
            try:
                value = self.read_field(field)
            except ValueError as error:
                self.warning.set(str(error))
                self.inputs[field.key].focus_set()
                return
            if field not in self.fields:
                completion[field.key] = value
            elif self.record_id is None or value != self.record.get(field.key):
                values[field.key] = value

        try:
            result = save_record(self.app.key, self.record_id, values, completion)
        except (ValueError, OverflowError) as error:
            self.warning.set(str(error))
            return
        except DatabaseError as error:
            self.warning.set(database_message(error))
            return
        if not succeeded(result):
            self.warning.set(result)
            return

        self.destroy()
        self.app.refresh(self.record_id, result)


class MaintenanceApp:
    def __init__(self, root):
        self.root = root
        root.title(f"{APP_TITLE} Management System")
        root.geometry("1080x680")
        root.minsize(785, 540)
        root.configure(background=BACKGROUND)
        self.configure_styles()
        self.key = "equipment"
        self.heading = tk.StringVar(root)
        self.footer = tk.StringVar(root)
        self.nav = {}

        sidebar = tk.Frame(root, background=NAVY, width=190)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)
        tk.Label(sidebar, text=APP_TITLE, background=NAVY, foreground=SURFACE,
                 font=self.fonts["brand"], anchor="w", justify="left", wraplength=158).pack(
            fill="x", padx=16, pady=(30, 27)
        )
        for key, section in SECTIONS.items():
            button = ttk.Button(sidebar, text=section.title, style="Nav.TButton",
                                command=lambda key=key: self.open_section(key))
            button.pack(fill="x", padx=10, pady=2)
            self.nav[key] = button
        ttk.Button(sidebar, text="About", style="Nav.TButton", command=self.show_about).pack(
            side="bottom", fill="x", padx=10, pady=16
        )

        body = ttk.Frame(root, padding=(24, 22))
        body.pack(side="left", fill="both", expand=True)
        ttk.Label(body, textvariable=self.heading, style="Title.TLabel").pack(anchor="w", pady=(0, 17))

        toolbar = ttk.Frame(body)
        toolbar.pack(fill="x", pady=(0, 11))
        self.new_button = ttk.Button(toolbar, style="Primary.TButton", command=self.create)
        self.new_button.pack(side="left", padx=(0, 8))
        self.edit_button = ttk.Button(toolbar, text="Edit", command=self.edit)
        self.edit_button.pack(side="left", padx=(0, 8))
        self.delete_button = ttk.Button(toolbar, text="Delete", command=self.delete)
        self.delete_button.pack(side="left")
        ttk.Button(toolbar, text="Refresh", command=self.refresh).pack(side="right")

        panes = ttk.Panedwindow(body, orient="horizontal")
        panes.pack(fill="both", expand=True)
        table_card = ttk.Frame(panes, style="Card.TFrame", padding=1)
        details_card = ttk.Frame(panes, style="Card.TFrame", padding=14)
        panes.add(table_card, weight=3)
        panes.add(details_card, weight=2)
        self.table = ttk.Treeview(table_card, show="headings", selectmode="browse")
        scrollbar = ttk.Scrollbar(table_card, orient="vertical", command=self.table.yview)
        self.table.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.table.pack(fill="both", expand=True)
        self.table.tag_configure("alternate", background="#f4f7fb")
        self.table.bind("<<TreeviewSelect>>", self.show_details)
        self.table.bind("<Double-1>", self.open_row)
        self.table.bind("<Return>", lambda event: self.edit())

        ttk.Label(details_card, text="Record details", style="CardTitle.TLabel").pack(anchor="w", pady=(0, 12))
        self.details = tk.Text(details_card, width=24, wrap="word", relief="flat", highlightthickness=0,
                               background=SURFACE, foreground=TEXT, font="TkTextFont", state="disabled")
        details_scroll = ttk.Scrollbar(details_card, orient="vertical", command=self.details.yview)
        self.details.configure(yscrollcommand=details_scroll.set)
        details_scroll.pack(side="right", fill="y")
        self.details.pack(fill="both", expand=True)
        self.details.tag_configure("label", font=self.fonts["bold"], foreground=MUTED)
        ttk.Label(body, textvariable=self.footer, style="Muted.TLabel", wraplength=540).pack(
            fill="x", pady=(10, 0)
        )
        self.open_section(self.key)

    @property
    def section(self):
        return SECTIONS[self.key]

    def configure_styles(self):
        base = font.nametofont("TkDefaultFont")
        self.fonts = {}
        for name, size in (("bold", base.cget("size")), ("brand", 12), ("dialog", 18), ("title", 25)):
            self.fonts[name] = base.copy()
            self.fonts[name].configure(size=size, weight="bold")

        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure("TFrame", background=BACKGROUND)
        style.configure("TLabel", background=BACKGROUND, foreground=TEXT)
        style.configure("TCheckbutton", background=BACKGROUND, foreground=TEXT)
        style.map("TCheckbutton", background=[("active", BACKGROUND)])
        style.configure("Title.TLabel", font=self.fonts["title"])
        style.configure("DialogTitle.TLabel", font=self.fonts["dialog"])
        style.configure("Muted.TLabel", foreground=MUTED)
        style.configure("Error.TLabel", foreground="#a02830")
        style.configure("Card.TFrame", background=SURFACE)
        style.configure("CardTitle.TLabel", background=SURFACE, font=self.fonts["bold"])
        style.configure("TButton", padding=(12, 7), background=SURFACE, foreground=TEXT, bordercolor=BORDER)
        style.map("TButton", background=[("active", SELECTION)], foreground=[("disabled", "#65758a")])
        style.configure("Primary.TButton", background=ACCENT, foreground=SURFACE, bordercolor=ACCENT)
        style.map("Primary.TButton", background=[("active", "#154384")])
        style.configure("Nav.TButton", padding=(10, 9), anchor="w", background=NAVY, foreground=SURFACE,
                        borderwidth=0, bordercolor=NAVY, lightcolor=NAVY, darkcolor=NAVY)
        style.map("Nav.TButton", background=[("active", "#263b57")])
        style.configure("NavSelected.TButton", padding=(10, 9), anchor="w", background="#304b70",
                        foreground=SURFACE, borderwidth=0, bordercolor=NAVY)
        style.map("NavSelected.TButton", background=[("active", "#38577f")])
        row_height = base.metrics("linespace") + 16
        style.configure("Treeview", background=SURFACE, fieldbackground=SURFACE, foreground=TEXT,
                        rowheight=row_height, borderwidth=0)
        style.map("Treeview", background=[("selected", SELECTION)], foreground=[("selected", TEXT)])
        style.configure("Treeview.Heading", background="#e7edf5", foreground=TEXT, padding=(7, 8),
                        font=self.fonts["bold"], relief="flat")

    def open_section(self, key):
        self.key = key
        for name, button in self.nav.items():
            button.configure(style="NavSelected.TButton" if name == key else "Nav.TButton")
        self.heading.set(self.section.title)
        if self.section.create_fields:
            self.new_button.configure(text=f"New {self.section.singular}")
            self.new_button.pack(side="left", before=self.edit_button, padx=(0, 8))
        else:
            self.new_button.pack_forget()

        columns = tuple(range(len(self.section.headers)))
        self.table.configure(columns=columns)
        for column, heading in zip(columns, self.section.headers):
            self.table.heading(column, text=heading, anchor="w")
            width = (53, 200, 122)[column]
            self.table.column(column, width=width, minwidth=45, stretch=column == 1)
        self.refresh()

    def selected_id(self):
        selection = self.table.selection()
        return int(selection[0]) if selection else None

    def refresh(self, selected=None, note=None):
        selected = self.selected_id() if selected is None else selected
        self.table.delete(*self.table.get_children())
        try:
            rows = list(record_rows(self.section))
        except DatabaseError as error:
            self.footer.set(database_message(error))
            self.show_details()
            return

        for index, row in enumerate(rows):
            self.table.insert("", "end", iid=row[0], values=row, tags=("alternate",) if index % 2 else ())
        if selected is not None and self.table.exists(str(selected)):
            self.table.selection_set(str(selected))
            self.table.focus(str(selected))
            self.table.see(str(selected))
        count = len(rows)
        self.footer.set(note or f"{count} {'record' if count == 1 else 'records'}")
        self.show_details()

    def show_details(self, event=None):
        record_id = self.selected_id()
        for button in (self.edit_button, self.delete_button):
            button.configure(state="disabled" if record_id is None else "normal")
        self.details.configure(state="normal")
        self.details.delete("1.0", "end")
        if record_id is None:
            self.details.insert("end", "Select a record to see its details.")
        else:
            try:
                record = self.section.get_record(record_id)
            except DatabaseError as error:
                record = database_message(error)
            if isinstance(record, str):
                self.details.insert("end", record)
            else:
                for label, value in self.detail_fields(record_id, record):
                    self.details.insert("end", f"{label}\n", "label")
                    self.details.insert("end", f"{'—' if value is None or value == '' else value}\n\n")
        self.details.configure(state="disabled")

    def detail_fields(self, record_id, record):
        yield "ID", record_id
        if "equipment_name" in record:
            yield "Equipment", record["equipment_name"]
        if self.key == "schedules":
            next_date = record["next_maintenance_date"]
            yield "Next maintenance date", next_date
            yield "Status", schedule_status(next_date, date.today()).capitalize()
        if self.key == "history":
            yield "Work order ID", record["work_order_id"]
        for field in self.section.fields:
            value = record[field.key]
            if field.kind == "check":
                value = "Yes" if value else "No"
            yield field.label, value

    def create(self):
        equipment = ()
        if self.key in ("orders", "schedules"):
            try:
                equipment = tuple(f"{record_id} · {name}" for record_id, name in record_rows(SECTIONS["equipment"]))
            except DatabaseError as error:
                messagebox.showerror(APP_TITLE, database_message(error), parent=self.root)
                return
            if not equipment:
                messagebox.showinfo(APP_TITLE, "Add an equipment record first.", parent=self.root)
                return
        RecordDialog(self, equipment=equipment)

    def open_row(self, event):
        record_id = self.table.identify_row(event.y)
        if record_id:
            self.table.selection_set(record_id)
            self.edit()

    def edit(self):
        record_id = self.selected_id()
        if record_id is None:
            return
        try:
            record = self.section.get_record(record_id)
        except DatabaseError as error:
            record = database_message(error)
        if isinstance(record, str):
            messagebox.showerror(APP_TITLE, record, parent=self.root)
            return
        if self.key == "orders" and record["status"].strip().casefold() == "completed":
            messagebox.showinfo(APP_TITLE, "Completed work orders cannot be edited.", parent=self.root)
            return
        RecordDialog(self, record_id, record)

    def delete(self):
        record_id = self.selected_id()
        if record_id is None:
            return
        description = f"{self.section.singular} #{record_id}"
        if not messagebox.askyesno(f"Delete {self.section.singular}", f"Delete {description}?", parent=self.root):
            return
        try:
            result = self.section.delete_record(record_id)
        except DatabaseError as error:
            result = database_message(error)
        if succeeded(result):
            self.refresh(note=result)
        else:
            messagebox.showerror(APP_TITLE, result, parent=self.root)

    def show_about(self):
        messagebox.showinfo(f"About {APP_TITLE}", AI_ACKNOWLEDGMENT, parent=self.root)


def main():
    try:
        root = tk.Tk()
    except tk.TclError as error:
        raise SystemExit(f"Tkinter could not open a desktop window. Run the GUI from a desktop session.\n{error}") from error
    MaintenanceApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
