from django.db import transaction
from django.shortcuts import render, redirect
from django.http import JsonResponse
from datetime import datetime, timedelta, time
from .models import Booking, OpeningHour , Service
from django.core.mail import send_mail
from django.conf import settings

WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

def home(request):
    #Build a list of (label, hours_text) for mon..sun
    hours_map = {oh.weekday: oh for oh in OpeningHour.objects.all()}
    hours = []
    for i, label in enumerate(WEEKDAYS):
        if i in hours_map:
            oh = hours_map[i]
            text = f"{oh.start_time.strftime('%H:%M')} - {oh.end_time.strftime('%H:%M')}"
        else:
            text = "Closed"
        hours.append((label, text))

    services = Service.objects.all().order_by("name")
    return render(request, "appointments/home.html", {"hours": hours, "services": services})

def book_page(request):
    # placeholder template for next step
    services = Service.objects.all().order_by("name")
    return render(request, "appointments/book.html", {"services": services})

def api_slots(request):
    service_id = request.GET.get("service")
    date_str = request.GET.get("date")
    if not service_id or not date_str:
        return JsonResponse({"slots": []})

    service = Service.objects.get(pk=service_id)
    date = datetime.strptime(date_str, "%Y-%m-%d").date()
    weekday = date.weekday()

    #find opening hours for that weekdays
    try:
        oh = OpeningHour.objects.get(weekday=weekday)
    except OpeningHour.DoesNotExist:
        return JsonResponse({"slots": []})

    # generate slots
    slots = []
    start_dt = datetime.combine(date, oh.start_time)
    end_dt = datetime.combine(date, oh.end_time)
    current = start_dt
    delta = timedelta(minutes=service.duration_minutes)

    booked_times = set(
        Booking.objects.filter(service=service, date=date) .values_list("start_time", flat=True)
    )

    while current + delta <= end_dt:
        st = current.time()
        if st not in booked_times:
            slots.append(st.strftime("%H:%M"))
        current += delta

    return JsonResponse({"slots": slots})

def book_submit(request):
    if request.method != "POST":
        return redirect("book_page")

    svc_id = request.POST.get("service")
    date_str = request.POST.get("date")
    time_str = request.POST.get("time")
    name = request.POST.get("name","").strip()
    email = request.POST.get("email", "").strip().lower()
    notes = request.POST.get("notes", "").strip()

    # basic validation
    if not all([svc_id, date_str,time_str, name, email]):
        service = Service.objects.all().order_by("name")
        return render(request, "appointments/book.html", { 
            "services": services,
            "form_error": "Please fill all required fields."
        })

    service = Service.objects.get(pk=svc_id)
    date_obj = datetime.strptime(date_str, "%Y-%m-%d").date()
    start_time_obj = datetime.strptime(time_str, "%H:%M").time()
    end_dt = datetime.combine(date_obj, start_time_obj) + timedelta(minutes=service.duration_minutes)
    end_time_obj = end_dt.time()

    #try to create booking atomically (prevents race conditions)
    try:
        with transaction.atomic():
            booking = Booking.objects.create(
                service=service,
                date=date_obj,
                start_time=start_time_obj,
                end_time=end_time_obj,
                name=name,
                email=email,
                notes=notes,
            )
    except IntergrityError:
        # someone grabed the slot a split second earlier
        services = Service.objects.all().order_by("name")
        return render(request, "appointments/book.html",{
            "services": services,
            "form_error": "That time was just booked. Please pick another slot."
        })

    #( emails & google calander will be added next step)
    owner_subject = f"New booking: {service.name} on {date_obj} at {start_time_obj}"
    owner_body = (
        f"Service: {service.name}\n"
        f"When: {date_obj} {time_str}\n"
        f"Client: {name} <{email}>\n"
        f"Notes: {notes or '-'}"
    )
    send_mail(owner_subject, owner_body, settings.DEFAULT_FROM_EMAIL, [settings.CONTACT_TO_EMAIL])

    #email to coustomer
    cust_subject = "Your booking is confirmed"
    cust_body = (
        f"Hi {name}, \n\n"
        f"Your booking is confirmed:\n"
        f"{service.name}\n"
        f"{date_obj} at {time_str}\n\n"
        f"See you soon!"
    )
    send_mail(cust_subject, cust_body,
    settings.DEFAULT_FROM_EMAIL, [email])

    return redirect("thanks")

def thanks(request):
    return render(request, "appointments/thanks.html")