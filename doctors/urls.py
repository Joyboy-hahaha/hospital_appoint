from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.doctor_register, name='doctor_register'),
    path('login/', views.doctor_login, name='doctor_login'),
    path('<str:username>/profile/', views.doctor_profile, name='doctor_profile'),
    path('logout/', views.doctor_logout, name='doctor_logout'),

                                   
    path('availability/', views.manage_availability, name='manage_availability'),
    path('availability/<int:pk>/delete/', views.delete_availability, name='delete_availability'),
    path('appointments/', views.doctor_appointments, name='doctor_appointments'),
    path('appointments/<int:pk>/status/', views.update_appointment_status, name='update_appointment_status'),
]