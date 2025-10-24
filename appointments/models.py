from django.db import models
from datetime import datetime, timedelta

class Service(models.Model):
    name = models.CharField(max_length=100)
    duration_minutes = models.PositiveIntegerField(default=60)
    price = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)

    def __str__(self):
        return self.name


class OpeningHour(models.Model):
    weekday = models.PositiveSmallIntegerField()
    start_time = models.TimeField()
    end_time = models.TimeField()

    class Meta:
        ordering = ["weekday", "start_time"]

    def __str__(self):
        return f"{self.weekday}: {self.start_time}-{self.end_time}"


class Booking(models.Model):
    service = models.ForeignKey(Service, on_delete=models.CASCADE)
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    name = models.CharField(max_length=100)
    email = models.EmailField()
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["service", "date", "start_time"],
                name="unique_service_date_start",
            )
        ]
        ordering = ["-date", "start_time"]

    def __str__(self):
        return f"{self.service} @ {self.date} {self.start_time} ({self.name})"

    @staticmethod
    def compute_end_time(start_time, duration_minutes):
        dt = datetime.combine(datetime.today().date(), start_time)
        return (dt + timedelta(minutes=duration_minutes)).time()
