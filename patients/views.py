
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction, IntegrityError
from doctors.scheduling import BOOKING_WINDOW_DAYS, get_available_slots, next_free_slot
from doctors.algorithms import linear_search_doctors, merge_sort

from datetime import datetime, timedelta, date
from django.utils import timezone
from .models import Patient, Appointment

from doctors.models import Doctor



def patient_register(request):
    if request.method == 'POST':

                               
        full_name = request.POST.get('full_name')
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        birth_date = request.POST.get('birth_date')
        gender = request.POST.get('gender')
        phone = request.POST.get('phone')
        address = request.POST.get('address')
        blood_group = request.POST.get('blood_group')
        profile_image = request.FILES.get('profile_image')

                               
        if not all([
            full_name, username, email, password,
            confirm_password, birth_date, gender,
            phone, address, blood_group
        ]):
            messages.error(request, 'Please fill in all required fields.')
            return redirect('patient_register')

                        
        if password != confirm_password:
            messages.error(request, 'Passwords do not match.')
            return redirect('patient_register')

        if len(password) < 8:
            messages.error(
                request,
                'Password must contain at least 8 characters.'
            )
            return redirect('patient_register')

                        
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists.')
            return redirect('patient_register')

                     
        if User.objects.filter(email=email).exists():
            messages.error(request, 'Email already exists.')
            return redirect('patient_register')

        if Patient.objects.filter(email=email).exists():
            messages.error(request, 'Patient email already exists.')
            return redirect('patient_register')

        try:
            dob = datetime.strptime(birth_date, '%Y-%m-%d').date()
            if dob > date.today():
                raise ValueError
        except ValueError:
            messages.error(request, 'Please enter a valid birth date.')
            return redirect('patient_register')
        if not phone.replace('+', '').replace(' ', '').isdigit():
            messages.error(request, 'Phone number must contain only digits.')
            return redirect('patient_register')

        try:
            with transaction.atomic():

                user = User.objects.create_user(
                    username=username,
                    email=email,
                    password=password
                )

                Patient.objects.create(
                    user=user,
                    full_name=full_name,
                    birth_date=birth_date,
                    gender=gender,
                    email=email,
                    phone=phone,
                    address=address,
                    blood_group=blood_group,
                    profile_image=profile_image
                )

            messages.success(
                request,
                'Patient registration successful.'
            )
            return redirect('patient_login')

        except IntegrityError:
            messages.error(
                request,
                'Registration failed. Please try again.'
            )
            return redirect('patient_register')

    return render(request, 'patients/register.html')


def patient_login(request):

    if request.user.is_authenticated:
        if hasattr(request.user, 'patient_profile'):
            return redirect('patient_dashboard')

        messages.error(request, 'This account is not registered as a patient.')
        return redirect('home')

    if request.method == 'POST':

        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:

            if hasattr(user, 'patient_profile'):
                login(request, user)
                return redirect('patient_dashboard')

            messages.error(
                request,
                'This account is not registered as a patient.'
            )

        else:
            messages.error(
                request,
                'Invalid username or password.'
            )

    return render(request, 'patients/login.html')


@login_required(login_url='patient_login')
def patient_profile(request):

    if not hasattr(request.user, 'patient_profile'):
        messages.error(request, 'You do not have a patient profile.')
        return redirect('home')

    patient = get_object_or_404(
        Patient,
        user=request.user
    )

    return render(
        request,
        'patients/profile.html',
        {'patient': patient}
    )

@login_required(login_url='patient_login')
def patient_dashboard(request):

    if not hasattr(request.user, 'patient_profile'):
        messages.error(request, 'You are not registered as a patient.')
        return redirect('home')

    patient = request.user.patient_profile

    return render(
        request,
        'patients/appointments.html',
        {'patient': patient}
    )
    


def patient_logout(request):

    if request.method == 'POST':

        if hasattr(request.user, 'patient_profile'):
            logout(request)
            messages.success(
                request,
                'You have logged out successfully.'
            )
            return redirect('home')

    return redirect('patient_profile')

@login_required(login_url='patient_login')
def doctor_list(request):
    doctors = list(Doctor.objects.select_related('user').all())

                                                                       
    query = request.GET.get('q', '').strip()
    if query:
        doctors = linear_search_doctors(doctors, query)

    for doctor in doctors:
        doctor.next_slot = next_free_slot(doctor)

                                                                                
    doctors = merge_sort(
        doctors,
        key=lambda d: (d.next_slot is None, d.next_slot[:2] if d.next_slot else ()),
    )

    return render(
        request,
        'patients/doctor_list.html',
        {'doctors': doctors, 'query': query}
    )

@login_required(login_url='patient_login')
def book_appointment(request, doctor_id):
    if not hasattr(request.user, 'patient_profile'):
        return redirect('home')
    patient = request.user.patient_profile
    doctor = get_object_or_404(Doctor, id=doctor_id)
    today = timezone.localdate()
    max_day = today + timedelta(days=BOOKING_WINDOW_DAYS)

    if request.method == 'POST':
        try:
            day = datetime.strptime(request.POST.get('date', ''), '%Y-%m-%d').date()
            start = datetime.strptime(request.POST.get('time', ''), '%H:%M').time()
        except ValueError:
            messages.error(request, 'Choose a valid date and time.')
            return redirect('book_appointment', doctor_id=doctor.id)

        slot = next(((s, e) for s, e in get_available_slots(doctor, day) if s == start), None)
        if slot is None:
            messages.error(request, 'That slot is no longer available.')
            return redirect(f"{request.path}?date={day.isoformat()}")
        start, end = slot

        clash = Appointment.objects.filter(patient=patient, date=day) \
            .exclude(status='cancelled') \
            .filter(start_time__lt=end, end_time__gt=start).exists()
        if clash:
            messages.error(request, 'You already have an appointment at that time.')
            return redirect(f"{request.path}?date={day.isoformat()}")

        try:
            with transaction.atomic():
                Appointment.objects.create(
                    doctor=doctor, patient=patient, date=day,
                    start_time=start, end_time=end,
                    reason=request.POST.get('reason', '').strip())
        except IntegrityError:
            messages.error(request, 'Sorry, that slot was just taken.')
            return redirect(f"{request.path}?date={day.isoformat()}")

        messages.success(request, 'Appointment requested. Waiting for the doctor to confirm.')
        return redirect('my_appointments')

    try:
        selected = datetime.strptime(request.GET.get('date', ''), '%Y-%m-%d').date()
    except ValueError:
        selected = today
    if selected < today or selected > max_day:
        selected = today

    return render(request, 'patients/book_appointment.html', {
        'doctor': doctor, 'selected': selected, 'today': today,
        'max_day': max_day, 'slots': get_available_slots(doctor, selected),
    })


@login_required(login_url='patient_login')
def my_appointments(request):
    if not hasattr(request.user, 'patient_profile'):
        return redirect('home')
    appointments = request.user.patient_profile.appointments.select_related('doctor') \
        .order_by('-date', '-start_time')
    return render(request, 'patients/my_appointments.html', {'appointments': appointments})


@login_required(login_url='patient_login')
def cancel_appointment(request, pk):
    if not hasattr(request.user, 'patient_profile'):
        return redirect('home')
    appt = get_object_or_404(Appointment, pk=pk, patient=request.user.patient_profile)
    if request.method == 'POST' and appt.status in ('pending', 'confirmed'):
        appt.status = 'cancelled'
        appt.save(update_fields=['status'])
        messages.success(request, 'Appointment cancelled.')
    return redirect('my_appointments')