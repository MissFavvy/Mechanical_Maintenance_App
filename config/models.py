# AI acknowledgement: OpenAI ChatGPT assisted with this project's code review.

from django.db import models

class Equipment_record(models.Model):
    name = models.CharField(max_length = 100)
    equipment_type = models.CharField(max_length = 100)
    location = models.CharField(max_length = 100)
    temperature = models.FloatField(null = True,blank= True)
    vibration = models.FloatField(null = True, blank = True)
    operating_hours = models.FloatField(null = True, blank = True)

    def __str__(self):
        return self.name


class Work_Order(models.Model):

    priority_choice = [
        ("high", "High"),
        ("medium", "Medium"),
        ("low", "Low"),
    ]

    status_choice = [
        ("pending", "Pending"),
        ("in progress", "In progress"),
        ("completed", "Completed")
    ]
    
    equipment = models.ForeignKey(
        Equipment_record, on_delete=models.PROTECT, related_name="items"
    )
    fault_description = models.TextField(max_length = 5000, null=False)
    priority = models.CharField(choices = priority_choice)
    status = models.CharField(choices=status_choice, default="pending", max_length=20)

    def __str__(self):
        return self.name

class Maintenance_Schedule(models.Model):
    units = [
        ("days", "Days"),
        ("weeks", "Weeks"),
        ("months", "Months"),
        ("years", "Years")
    ]

    status_choice = [
        ("upcoming", "Upcoming"),
        ("due", "Due"),
        ("overdue", "Overdue"),
    ]

    equipment = models.ForeignKey(
        Equipment_record, on_delete=models.PROTECT, related_name="schedules"
    )
    next_maintenance_date = models.DateField()
    last_maintenance_date = models.DateField()
    interval = models.IntegerField() 
    interval_unit = models.CharField(choices=units, max_length=20)  # e.g., days, weeks, months
    description = models.TextField(max_length=5000, null=False)
    status = models.CharField(max_length=20, choices=status_choice, default="upcoming")
    work_status = models.BooleanField(default=False)  # Indicates if maintenance work is completed

    def __str__(self):
        return f"Schedule for {self.equipment.name} on {self.next_maintenance_date}"

class Maintenance_History(models.Model):
    work_order = models.ForeignKey(
        Work_Order, on_delete=models.PROTECT, related_name="histories"
    )
    maintenance_date = models.DateField()
    work_performed = models.TextField(max_length=5000, null=False)
    parts_replaced = models.TextField(max_length=5000, null=True, blank=True)
    currency = models.CharField(max_length=10, default="USD")  # Default currency
    cost = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)  # Cost of maintenance

    def __str__(self):
        return f"History for {self.work_order.equipment.name} on {self.maintenance_date}"
    