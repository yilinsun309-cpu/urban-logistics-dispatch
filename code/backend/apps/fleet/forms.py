from django import forms

from apps.common_validators import validate_china_phone, validate_china_plate
from apps.stations.models import Station

from .models import Driver, Vehicle


class DriverForm(forms.ModelForm):
    plate_number = forms.CharField(max_length=20, label="车牌号", help_text="司机绑定车辆")
    vehicle_type = forms.ChoiceField(choices=Vehicle.TYPE_CHOICES, label="车型")
    capacity_kg = forms.DecimalField(max_digits=10, decimal_places=2, label="载重(kg)")
    vehicle_status = forms.ChoiceField(choices=Vehicle.STATUS_CHOICES, label="车辆调度状态")

    class Meta:
        model = Driver
        fields = ["user", "name", "phone", "license_no", "status", "rating", "current_station"]
        labels = {
            "user": "关联账号",
            "name": "姓名",
            "phone": "手机号",
            "license_no": "驾驶证号",
            "status": "司机接单状态",
            "rating": "评分",
            "current_station": "固定站点",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["current_station"].queryset = Station.objects.filter(status="active").order_by("name")
        if self.instance and self.instance.pk and self.instance.assigned_vehicle:
            self.fields["plate_number"].initial = self.instance.assigned_vehicle.plate_number
            self.fields["vehicle_type"].initial = self.instance.assigned_vehicle.vehicle_type
            self.fields["capacity_kg"].initial = self.instance.assigned_vehicle.capacity_kg
            self.fields["vehicle_status"].initial = self.instance.assigned_vehicle.status
        else:
            self.fields["vehicle_status"].initial = Vehicle.STATUS_AVAILABLE

    def clean_plate_number(self):
        plate = self.cleaned_data["plate_number"].strip().upper()
        validate_china_plate(plate)
        existing = Vehicle.objects.filter(plate_number=plate)
        if self.instance and self.instance.pk and self.instance.assigned_vehicle:
            existing = existing.exclude(pk=self.instance.assigned_vehicle.pk)
        if existing.exists():
            raise forms.ValidationError("该车牌号已被使用。")
        return plate

    def clean_phone(self):
        phone = self.cleaned_data["phone"].strip()
        validate_china_phone(phone)
        return phone
