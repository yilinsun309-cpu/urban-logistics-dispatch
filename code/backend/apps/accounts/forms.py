from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

from apps.common_validators import validate_china_phone

from .models import UserProfile
from .roles import get_user_role


ROLE_CHOICES = [
    (UserProfile.ROLE_CUSTOMER, "客户"),
    (UserProfile.ROLE_DRIVER, "司机"),
    (UserProfile.ROLE_DISPATCHER, "调度员"),
    (UserProfile.ROLE_ADMIN, "管理员"),
]


class RoleLoginForm(AuthenticationForm):
    role = forms.ChoiceField(label="登录身份", choices=ROLE_CHOICES)

    def confirm_login_allowed(self, user):
        super().confirm_login_allowed(user)
        selected_role = self.cleaned_data.get("role")
        actual_role = get_user_role(user)
        if selected_role != actual_role:
            expected = dict(ROLE_CHOICES).get(actual_role, "客户")
            selected = dict(ROLE_CHOICES).get(selected_role, selected_role)
            raise forms.ValidationError(
                f"当前账号身份是{expected}，不能以{selected}身份登录。",
                code="invalid_role",
            )


class CustomerRegistrationForm(UserCreationForm):
    role = forms.ChoiceField(
        label="注册身份",
        choices=ROLE_CHOICES,
        initial=UserProfile.ROLE_CUSTOMER,
        help_text="公开注册仅开放客户账号；管理员、调度员和司机账号由管理员创建。",
    )
    phone = forms.CharField(label="手机号", max_length=20, validators=[validate_china_phone])
    city = forms.CharField(label="城市", max_length=60)
    district = forms.CharField(label="区县", max_length=60)
    default_address = forms.CharField(label="默认寄送地址", max_length=255)

    class Meta(UserCreationForm.Meta):
        fields = UserCreationForm.Meta.fields + ("role", "phone", "city", "district", "default_address")

    def clean_role(self):
        role = self.cleaned_data["role"]
        if role != UserProfile.ROLE_CUSTOMER:
            raise forms.ValidationError("公开注册仅支持客户身份，其他身份请由管理员创建。")
        return role
