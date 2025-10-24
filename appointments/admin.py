from django.contrib import admin
from .models import Service, OpeningHour, Booking

@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ("name", "duration_minutes", "price")
    search_fields = ("name",)

@admin.register(OpeningHour)
class OpeningHouAdmin(admin.ModelAdmin):
    list_display = ("weekday", "start_time", "end_time")
    list_filter = ("weekday",)

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ("service", "date", "start_time", "end_time", "name", "email", "created_at")
    list_filter =  ("service", "date")
    search_fields = ("name", "email", "notes")