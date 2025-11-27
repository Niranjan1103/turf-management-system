from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User, TurfOwner

# class CombinedRegistrationForm(UserCreationForm):
#     email = forms.EmailField(required=True)
#     is_owner = forms.BooleanField(required=False, label="Register as turf owner")

#     # Owner-specific fields (optional unless is_owner True)
#     business_name = forms.CharField(required=False, max_length=200)
#     phone = forms.CharField(required=False, max_length=20)
#     address = forms.CharField(required=False, widget=forms.Textarea(attrs={"rows":3}))
#     registration_document = forms.FileField(required=False)

#     class Meta:
#         model = User
#         fields = ("username", "email", "first_name", "last_name", "is_owner", "password1", "password2",
#                   # owner profile fields will not be in Meta (we will handle them manually)
#                  )

#     def clean(self):
#         cleaned = super().clean()
#         is_owner = cleaned.get("is_owner")
#         # If user chooses to register as owner, require certain owner fields
#         if is_owner:
#             business_name = cleaned.get("business_name")
#             phone = cleaned.get("phone")
#             address = cleaned.get("address")
#             if not business_name:
#                 self.add_error("business_name", "Business name is required for turf owners.")
#             if not phone:
#                 self.add_error("phone", "Phone is required for turf owners.")
#             if not address:
#                 self.add_error("address", "Address is required for turf owners.")
#         return cleaned


class CombinedRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    is_owner = forms.BooleanField(required=False, label="Register as turf owner")

    business_name = forms.CharField(required=False, max_length=200)
    phone = forms.CharField(required=False, max_length=20)
    address = forms.CharField(required=False, widget=forms.Textarea())
    registration_document = forms.FileField(required=False)

    class Meta:
        model = User
        fields = (
            "username", "email", "first_name", "last_name",
            "is_owner", "password1", "password2",
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Apply "form-control" to ALL input fields
        for fld in self.visible_fields():
            # Skip checkbox → different class
            if fld.name == "is_owner":
                continue

            # Apply form-control (Bootstrap)
            fld.field.widget.attrs.update({"class": "form-control"})

        # Special styling for checkbox (Bootstrap)
        self.fields["is_owner"].widget.attrs.update({
            "class": "form-check-input",
            "style": "margin-left:0;"
        })
