# app/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path("register/", views.register, name="register"),
    path('turf/<int:id>/book/', views.book_turf, name='book_turf'),
    path('booking/success/<int:booking_id>/', views.booking_success, name='booking_success'),
    path('payment/<int:booking_id>/', views.process_payment, name='process_payment'),
    path('turf/create/', views.turfreg, name='turfreg'),
    path('turfs/<int:turf_id>/edit/', views.edit_turf, name='edit_turf'),
    path('turfs/<int:turf_id>/delete/', views.delete_turf, name='delete_turf'),
]
