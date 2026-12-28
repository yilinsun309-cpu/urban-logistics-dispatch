from django import forms

from apps.common_validators import validate_china_phone

from .models import ServiceArea, Station


class ServiceAreaForm(forms.ModelForm):
    class Meta:
        model = ServiceArea
        fields = ["name", "city", "district", "description", "status"]


class StationForm(forms.ModelForm):
    class Meta:
        model = Station
        fields = ["service_area", "name", "address", "manager_name", "phone", "status"]

    def clean_phone(self):
        phone = self.cleaned_data["phone"].strip()
        validate_china_phone(phone)
        return phone
