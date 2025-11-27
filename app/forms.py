from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import get_user_model
from .models import Turf

User = get_user_model()

class CombinedRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    is_owner = forms.BooleanField(required=False, label="Register as turf owner")
    business_name = forms.CharField(required=False, max_length=200)
    phone = forms.CharField(required=False, max_length=20)
    address = forms.CharField(required=False, widget=forms.Textarea)
    registration_document = forms.FileField(required=False)

    class Meta:
        model = User
        fields = (
            "username",
            "email",
            "first_name",
            "last_name",
            "password1",
            "password2",
            "is_owner",
            "business_name",
            "phone",
            "address",
            "registration_document",
        )


class TurfForm(forms.ModelForm):
    class Meta:
        model = Turf
        fields = ['name', 'location', 'price_per_hour', 'image']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Turf Name'}),
            'location': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Location'}),
            'price_per_hour': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Price per hour', 'step': '0.01'}),
            'image': forms.FileInput(attrs={'class': 'form-control'}),
        }


class BookingForm(forms.Form):
    date = forms.DateField(widget=forms.DateInput(attrs={"type": "date", "class": "form-control"}))
    start_time = forms.TimeField(widget=forms.TimeInput(attrs={"type": "time", "class": "form-control"}))
    end_time = forms.TimeField(widget=forms.TimeInput(attrs={"type": "time", "class": "form-control"}))

    def clean(self):
        cleaned = super().clean()
        start = cleaned.get("start_time")
        end = cleaned.get("end_time")
        if start and end and start >= end:
            raise forms.ValidationError("End time must be after start time.")
        return cleaned


class PaymentForm(forms.Form):
    from .models import Payment
    
    payment_method = forms.ChoiceField(
        choices=Payment.PAYMENT_METHOD_CHOICES,
        widget=forms.RadioSelect(attrs={'class': 'form-check-input'}),
        label="Payment Method"
    )
    
    # For demo/testing purposes - in production, integrate with actual payment gateway (Razorpay, Stripe, etc.)
    cardholder_name = forms.CharField(max_length=100, required=True, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Cardholder Name'}))
    card_number = forms.CharField(max_length=16, required=True, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': '1234 5678 9012 3456'}))
    expiry = forms.CharField(max_length=5, required=True, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'MM/YY'}))
    cvv = forms.CharField(max_length=4, required=True, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'CVV'}))
# app/forms.py (add)

class BookingForm(forms.Form):
    date = forms.DateField(widget=forms.DateInput(attrs={"type": "date"}))
    start_time = forms.TimeField(widget=forms.TimeInput(attrs={"type": "time"}))
    end_time = forms.TimeField(widget=forms.TimeInput(attrs={"type": "time"}))

    def clean(self):
        cleaned = super().clean()
        start = cleaned.get("start_time")
        end = cleaned.get("end_time")
        if start and end and start >= end:
            raise forms.ValidationError("End time must be after start time.")
        return cleaned