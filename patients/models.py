from django.db import models
from django.contrib.auth.models import User

class Patient(models.Model):
    user = models.OneToOneField(
        User, 
        on_delete=models.CASCADE,
        related_name='patient_profile'
    )
    full_name = models.CharField(max_length=100)
    birth_date = models.DateField()
    gender = models.CharField(max_length=10)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=15)
    address = models.CharField(max_length=100)
    blood_group = models.CharField(max_length=5)
    profile_image = models.ImageField(
        upload_to='patient_profile/',
        blank =True,
        null = True
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.full_name

class Appointment(models.Model):
    STATUS = [('pending','Pending'),('confirmed','Confirmed'),
              ('cancelled','Cancelled'),('completed','Completed')]
    doctor = models.ForeignKey('doctors.Doctor', on_delete=models.CASCADE, related_name='appointments')
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='appointments')
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    reason = models.TextField(blank=True)
    status = models.CharField(max_length=10, choices=STATUS, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
                                                                        
            models.UniqueConstraint(
                fields=['doctor', 'date', 'start_time'],
                condition=~models.Q(status='cancelled'),
                name='unique_active_slot',
            )
        ]