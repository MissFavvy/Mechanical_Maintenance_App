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
        ("water_pump", "Water pump"),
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
    status = models.CharField(choices=status_choice)

    def __str__(self):
        return self.name
    
    
    