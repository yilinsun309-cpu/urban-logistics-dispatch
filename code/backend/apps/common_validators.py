import re

from django.core.exceptions import ValidationError


PHONE_PATTERN = re.compile(r"^1[3-9]\d{9}$")
PLATE_PATTERN = re.compile(r"^[\u4e00-\u9fff][A-Z][A-Z0-9]{5,6}$")


def validate_china_phone(value):
    if not value:
        raise ValidationError("手机号不能为空。")
    if not PHONE_PATTERN.match(str(value).strip()):
        raise ValidationError("请输入有效的中国大陆手机号，例如 13800000000。")


def validate_china_plate(value):
    if not value:
        raise ValidationError("车牌号不能为空。")
    if not PLATE_PATTERN.match(str(value).strip().upper()):
        raise ValidationError("请输入有效车牌号，例如 京A12345。")
