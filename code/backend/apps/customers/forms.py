from django import forms

from apps.common_validators import validate_china_phone

from .models import Customer


class CustomerForm(forms.ModelForm):
    class Meta:
        model = Customer
        fields = ["name", "phone", "email", "city", "district", "default_address", "membership_level"]

    def clean_phone(self):
        phone = self.cleaned_data["phone"].strip()
        validate_china_phone(phone)
        return phone
