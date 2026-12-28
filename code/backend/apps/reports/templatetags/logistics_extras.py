from django import template

register = template.Library()


@register.filter
def get_attr(obj, attr):
    value = obj
    for part in attr.split("."):
        value = getattr(value, part, "")
        if callable(value):
            value = value()
    return value
