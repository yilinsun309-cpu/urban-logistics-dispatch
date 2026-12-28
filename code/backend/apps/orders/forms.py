from django import forms

from apps.accounts.models import UserProfile
from apps.accounts.roles import get_user_role
from apps.common_validators import validate_china_phone
from apps.customers.models import Customer
from apps.stations.models import Station

from .models import DeliveryOrder, OrderItem


class DeliveryOrderForm(forms.ModelForm):
    class Meta:
        model = DeliveryOrder
        fields = [
            "customer",
            "service_area",
            "pickup_station",
            "delivery_station",
            "pickup_contact_name",
            "pickup_contact_phone",
            "delivery_contact_name",
            "delivery_contact_phone",
            "priority",
            "weight_kg",
        ]
        labels = {
            "customer": "客户",
            "service_area": "服务区域",
            "pickup_station": "取货站点",
            "delivery_station": "收货站点",
            "pickup_contact_name": "取货联系人",
            "pickup_contact_phone": "取货联系电话",
            "delivery_contact_name": "收货联系人",
            "delivery_contact_phone": "收货联系电话",
            "priority": "配送优先级",
            "weight_kg": "重量（kg）",
        }
        help_texts = {
            "weight_kg": "系统会根据取货站点和收货站点自动估算配送距离，再计算费用。",
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user
        role = get_user_role(user) if user else ""

        station_qs = Station.objects.filter(status="active").select_related("service_area").order_by("name")
        self.fields["pickup_station"].queryset = station_qs
        self.fields["delivery_station"].queryset = station_qs
        self.fields["pickup_station"].required = True
        self.fields["delivery_station"].required = True

        self._is_customer = (role == UserProfile.ROLE_CUSTOMER)
        if self._is_customer:
            customer = getattr(user, "customer", None)
            self.fields["customer"].queryset = Customer.objects.filter(pk=customer.pk) if customer else Customer.objects.none()
            self.fields["customer"].widget = forms.HiddenInput()
            self.fields["customer"].required = False
            self.fields["service_area"].widget = forms.HiddenInput()
            self.fields["service_area"].required = False
            if customer and not self.instance.pk:
                self.initial["customer"] = customer
            if not customer:
                self.fields["pickup_station"].queryset = Station.objects.none()
                self.fields["delivery_station"].queryset = Station.objects.none()
        else:
            self.fields["customer"].queryset = Customer.objects.order_by("name")

    def clean(self):
        cleaned = super().clean()
        weight = cleaned.get("weight_kg")
        if weight is not None and weight <= 0:
            self.add_error("weight_kg", "重量必须大于 0。")
        pickup = cleaned.get("pickup_station")
        delivery = cleaned.get("delivery_station")
        if pickup and delivery and pickup == delivery:
            self.add_error("delivery_station", "收货站点不能与取货站点相同。")
        if pickup:
            cleaned["service_area"] = pickup.service_area
        return cleaned

    def clean_pickup_contact_phone(self):
        phone = self.cleaned_data["pickup_contact_phone"].strip()
        validate_china_phone(phone)
        return phone

    def clean_delivery_contact_phone(self):
        phone = self.cleaned_data["delivery_contact_phone"].strip()
        validate_china_phone(phone)
        return phone

    def save(self, commit=True):
        instance = super().save(commit=False)
        if instance.pickup_station:
            instance.pickup_address = instance.pickup_station.address
            if self._is_customer:
                instance.service_area = instance.pickup_station.service_area
        if instance.delivery_station:
            instance.delivery_address = instance.delivery_station.address
        if instance.pickup_station and instance.delivery_station:
            instance.distance_km = DeliveryOrder.estimate_distance(
                instance.pickup_station,
                instance.delivery_station,
            )
        if commit:
            instance.save()
            self.save_m2m()
        return instance


class OrderItemForm(forms.ModelForm):
    class Meta:
        model = OrderItem
        fields = ["order", "item_name", "category", "quantity", "weight_kg", "fragile", "remark"]
        labels = {
            "order": "所属订单",
            "item_name": "物品名称",
            "category": "物品类别",
            "quantity": "数量",
            "weight_kg": "重量（kg）",
            "fragile": "是否易碎",
            "remark": "备注",
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        role = get_user_role(user) if user else ""
        qs = DeliveryOrder.objects.filter(status=DeliveryOrder.STATUS_PENDING)
        if role == UserProfile.ROLE_CUSTOMER:
            customer = getattr(user, "customer", None)
            qs = qs.filter(customer=customer) if customer else qs.none()
        elif role == UserProfile.ROLE_DRIVER:
            qs = qs.none()
        self.fields["order"].queryset = qs.order_by("-created_at")
