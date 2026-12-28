from django import forms

from .models import Payment


class PaymentForm(forms.ModelForm):
    class Meta:
        model = Payment
        fields = ["method"]
        labels = {"method": "支付方式"}


class CustomerPayForm(forms.ModelForm):
    class Meta:
        model = Payment
        fields = ["method"]
        labels = {"method": "选择支付方式"}


class AdminPaymentForm(forms.ModelForm):
    class Meta:
        model = Payment
        fields = ["order", "amount", "method", "payment_status", "paid_at", "transaction_no"]
        labels = {
            "order": "订单",
            "amount": "金额",
            "method": "支付方式",
            "payment_status": "支付状态",
            "paid_at": "支付时间",
            "transaction_no": "交易号",
        }
