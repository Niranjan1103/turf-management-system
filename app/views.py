from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from .forms import CombinedRegistrationForm, BookingForm, TurfForm, PaymentForm
from .models import TurfOwner, Turf, Booking, Payment
from django.db import transaction
from django.db.models import Q
import uuid
from decimal import Decimal
from datetime import datetime


def register(request):
    if request.method == "POST":
        form = CombinedRegistrationForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save(commit=False)
            user.email = form.cleaned_data.get("email")
            user.is_owner = form.cleaned_data.get("is_owner", False)
            user.save()

            if user.is_owner:
                TurfOwner.objects.create(
                    user=user,
                    business_name=form.cleaned_data.get("business_name", ""),
                    phone=form.cleaned_data.get("phone", ""),
                    address=form.cleaned_data.get("address", ""),
                    registration_document=form.cleaned_data.get("registration_document"),
                )

            login(request, user)
            messages.success(request, "Registration successful. Welcome!")
            return redirect("index")
        else:
            messages.error(request, "Please fix the errors below.")
    else:
        form = CombinedRegistrationForm()
    return render(request, "register.html", {"form": form})


def index(request):
    return render(request, 'index.html')


def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('turf_list')
        else:
            return render(request, 'login.html', {'error': 'Invalid username or password'})
    return render(request, 'login.html')


def register_view(request):
    return register(request)


@require_POST
def logout_view(request):
    """Log the user out (POST-only for CSRF protection)."""
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('login')


def turf_list(request):
    turfs = Turf.objects.all()
    return render(request, 'turf_list.html', {'turfs': turfs})


@login_required(login_url='login')
def turfreg(request):
    if request.method == 'POST':
        form = TurfForm(request.POST, request.FILES)
        if form.is_valid():
            turf = form.save()
            messages.success(request, f'Turf "{turf.name}" created successfully!')
            return redirect('turf_list')
    else:
        form = TurfForm()
    return render(request, 'create_turf.html', {'form': form})


@login_required(login_url='login')
def edit_turf(request, turf_id):
    """Edit an existing turf. Turf owners or staff can update a turf."""
    turf = get_object_or_404(Turf, id=turf_id)

    # Optional: restrict editing to owners/staff
    # if hasattr(request.user, 'turf_owner_profile') and request.user != turf.owner:
    #     messages.error(request, 'Not allowed')
    #     return redirect('turf_list')

    if request.method == 'POST':
        form = TurfForm(request.POST, request.FILES, instance=turf)
        if form.is_valid():
            form.save()
            messages.success(request, f'Turf "{turf.name}" updated successfully!')
            return redirect('turf_list')
    else:
        form = TurfForm(instance=turf)

    return render(request, 'edit_turf.html', {'form': form, 'turf': turf})


@login_required(login_url='login')
@require_POST
def delete_turf(request, turf_id):
    """Delete a turf. Restricted to staff users for safety (change to owner-only if preferred)."""
    turf = get_object_or_404(Turf, id=turf_id)

    # Only staff can delete (change logic here to allow owners)
    if not request.user.is_staff:
        messages.error(request, "You do not have permission to delete this turf.")
        return redirect('turf_list')

    turf_name = turf.name
    turf.delete()
    messages.success(request, f'Turf "{turf_name}" deleted successfully.')
    return redirect('turf_list')


@login_required(login_url='login')
def book_turf(request, id):
    turf = get_object_or_404(Turf, id=id)

    if request.method == 'POST':
        form = BookingForm(request.POST)
        if form.is_valid():
            date = form.cleaned_data['date']
            start_time = form.cleaned_data['start_time']
            end_time = form.cleaned_data['end_time']

            # Prevent overlapping bookings atomically
            with transaction.atomic():
                overlapping = Booking.objects.select_for_update().filter(
                    turf=turf,
                    date=date
                ).filter(
                    Q(start_time__lt=end_time) & Q(end_time__gt=start_time)
                ).exists()

                if overlapping:
                    form.add_error(None, "Selected slot is not available. Please choose another time.")
                    return render(request, 'book_turf.html', {'turf': turf, 'form': form})

                booking = Booking.objects.create(
                    user=request.user,
                    turf=turf,
                    date=date,
                    start_time=start_time,
                    end_time=end_time,
                    status='pending',
                )

                return redirect('process_payment', booking_id=booking.id)
    else:
        form = BookingForm()

    return render(request, 'book_turf.html', {'turf': turf, 'form': form})


@login_required
def process_payment(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)

    # Calculate total amount using Decimal
    start = datetime.combine(booking.date, booking.start_time)
    end = datetime.combine(booking.date, booking.end_time)
    hours = Decimal(str((end - start).total_seconds() / 3600))
    total_amount = booking.turf.price_per_hour * hours

    if request.method == 'POST':
        form = PaymentForm(request.POST)
        if form.is_valid():
            payment_method = form.cleaned_data['payment_method']
            payment = Payment.objects.create(
                booking=booking,
                amount=total_amount,
                payment_method=payment_method,
                transaction_id=str(uuid.uuid4()),
                status='completed',
            )

            booking.status = 'confirmed'
            booking.save()
            messages.success(request, 'Payment successful! Your booking is confirmed.')
            return redirect('booking_success', booking_id=booking.id)
    else:
        form = PaymentForm()

    return render(request, 'payment.html', {
        'booking': booking,
        'total_amount': total_amount,
        'form': form
    })


@login_required
def booking_success(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)
    payment = Payment.objects.filter(booking=booking).first()
    return render(request, 'booking_success.html', {'booking': booking, 'payment': payment})
