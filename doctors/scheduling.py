from datetime import datetime, timedelta
from django.utils import timezone
from .algorithms import merge_sort, is_slot_free

BOOKING_WINDOW_DAYS = 14

def generate_slots(doctor, day):
    slots = []
    for rule in doctor.availability.filter(weekday=day.weekday()):
        cur = datetime.combine(day, rule.start_time)
        end = datetime.combine(day, rule.end_time)
        step = timedelta(minutes=rule.slot_minutes)
        while cur + step <= end:
            slots.append((cur.time(), (cur + step).time()))
            cur += step
    return sorted(set(slots))

def get_available_slots(doctor, day):
    now = timezone.localtime()
    if day < now.date() or day > now.date() + timedelta(days=BOOKING_WINDOW_DAYS):
        return []
    booked = merge_sort(                                                                   
        list(
            doctor.appointments.filter(date=day)
            .exclude(status='cancelled')
            .values_list('start_time', 'end_time')
        ),
        key=lambda b: b[0],
    )
    now_naive = now.replace(tzinfo=None)
    available = []
    for start, end in generate_slots(doctor, day):
        if datetime.combine(day, start) <= now_naive:
            continue                       
        if not is_slot_free(booked, start, end):                  
            continue
        available.append((start, end))
    return available

def next_free_slot(doctor):
    """Earliest free (date, start, end) in the booking window, or None."""
    today = timezone.localdate()
    for i in range(BOOKING_WINDOW_DAYS + 1):
        day = today + timedelta(days=i)
        slots = get_available_slots(doctor, day)
        if slots:
            return day, slots[0][0], slots[0][1]
    return None