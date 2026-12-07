from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction, IntegrityError
from datetime import datetime
from django.utils import timezone
from patients.models import Appointment
from .models import Doctor, DoctorAvailability

def home(request):
    return render(request, 'doctors/home.html')

def select_login(request):
    return render(request, 'doctors/select_login.html')

def doctor_register(request):
    if request.method == 'POST':
        full_name = request.POST.get('full_name')
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        phone = request.POST.get('phone')
        specialization = request.POST.get('specialization')
        qualification = request.POST.get('qualification')
        experience = request.POST.get('experience')
        address = request.POST.get('address')
        profile_image = request.FILES.get('profile_image')

        if not all([
            full_name, username, email, password,
            confirm_password, phone, specialization,
            qualification, experience, address
            ]):
            messages.error(request, 'Please fill in all required fields.')
            return redirect('doctor_register')

                            
        if password != confirm_password:
            messages.error(request, 'Passwords do not match.')
            return redirect('doctor_register')

        if len(password) < 8:
            messages.error(request, 'Password must contain at least 8 characters.')

            return redirect('doctor_register')
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists')
            return redirect('doctor_register')

        if User.objects.filter(email=email).exists():
                messages.error(request, 'Email already exists')
                return redirect('doctor_register')

        try:
            experience = int(experience)
            if experience < 0 or experience > 70:
                raise ValueError
        except ValueError:
            messages.error(request, 'Experience must be a number between 0 and 70.')
            return redirect('doctor_register')

        try:
            with transaction.atomic():
                user = User.objects.create_user(
                    username = username,
                    email=email,
                    password=password
                )
                Doctor.objects.create(
                    user=user,
                    full_name=full_name,
                    email=email,
                    phone=phone,
                    specialization=specialization,
                    qualification=qualification,
                    experience=experience,
                    profile_image=profile_image,
                    address=address
                )
                messages.success(
                    request,
                    'Registration successfull.'
                )
                return redirect('doctor_login')

        except IntegrityError:
            messages.error(request, 'Registration failed. Please try again.')
            return redirect('doctor_register')

    return render(request, 'doctors/register.html')

def doctor_login(request):
    if request.user.is_authenticated:
        if hasattr(request.user, 'doctor_profile'):
            return redirect(
                'doctor_profile',
                username = request.user.username
            )
        messages.error(request, 'U dont have a doctor profile')
        return redirect('home')
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username = username,
            password = password
        )

        if user is not None:
            if hasattr(user, 'doctor_profile'):
                login(request, user)

                return redirect(
                    'doctor_profile',
                    username = user.username
                )
            messages.error(request, 'This account is not registered as a doctor.')

        else:
            messages.error(request, 'Invalid username or password.')

    return render(request, 'doctors/login.html')

@login_required(login_url='doctor_login')
def doctor_profile(request, username):
    if request.user.username != username:
        messages.error(request, 'You cannot access another doctor profile.')
        return redirect(
            'doctor_profile',
            username=request.user.username
        )
    doctor = get_object_or_404(
        Doctor, 
        user = request.user
    )
    return render(
        request,
        'doctors/profile.html',
        {'doctor': doctor}
    )

def doctor_logout(request):
    if request.method == 'POST':
        logout(request)
        messages.success(request, 'You have logged out successfully.')
        return redirect('home')

    return redirect('home')


@login_required(login_url='doctor_login')
def manage_availability(request):
    if not hasattr(request.user, 'doctor_profile'):
        return redirect('home')
    doctor = request.user.doctor_profile

    if request.method == 'POST':
        try:
            weekday = int(request.POST.get('weekday'))
            start = datetime.strptime(request.POST.get('start_time', ''), '%H:%M').time()
            end = datetime.strptime(request.POST.get('end_time', ''), '%H:%M').time()
            minutes = int(request.POST.get('slot_minutes'))
        except (TypeError, ValueError):
            messages.error(request, 'Please fill in every field correctly.')
            return redirect('manage_availability')

        if end <= start:
            messages.error(request, 'End time must be after start time.')
        elif not 5 <= minutes <= 240:
            messages.error(request, 'Slot length must be 5-240 minutes.')
        elif doctor.availability.filter(
                weekday=weekday, start_time__lt=end, end_time__gt=start).exists():
            messages.error(request, 'That overlaps an existing period.')
        else:
            DoctorAvailability.objects.create(
                doctor=doctor, weekday=weekday, start_time=start,
                end_time=end, slot_minutes=minutes)
            messages.success(request, 'Working hours added.')
        return redirect('manage_availability')

    return render(request, 'doctors/availability.html', {
        'rules': doctor.availability.all(),
        'days': DoctorAvailability.DAYS,
    })


@login_required(login_url='doctor_login')
def delete_availability(request, pk):
    if not hasattr(request.user, 'doctor_profile'):
        return redirect('home')
    if request.method == 'POST':
        get_object_or_404(DoctorAvailability, pk=pk,
                          doctor=request.user.doctor_profile).delete()
    return redirect('manage_availability')

@login_required(login_url='doctor_login')
def doctor_appointments(request):
    if not hasattr(request.user, 'doctor_profile'):
        return redirect('home')
    appointments = request.user.doctor_profile.appointments \
        .select_related('patient').order_by('date', 'start_time')
    return render(request, 'doctors/appointments.html', {'appointments': appointments})


@login_required(login_url='doctor_login')
def update_appointment_status(request, pk):
    if not hasattr(request.user, 'doctor_profile'):
        return redirect('home')
    appt = get_object_or_404(Appointment, pk=pk, doctor=request.user.doctor_profile)
    allowed = {'pending': ['confirmed', 'cancelled'],
               'confirmed': ['completed', 'cancelled']}
    new_status = request.POST.get('status')
    if request.method == 'POST' and new_status in allowed.get(appt.status, []):
        appt.status = new_status
        appt.save(update_fields=['status'])
        messages.success(request, f'Appointment marked as {new_status}.')
    else:
        messages.error(request, 'That change is not allowed.')
    return redirect('doctor_appointments')