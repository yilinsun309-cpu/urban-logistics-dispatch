from apps.accounts.models import UserProfile


def get_user_role(user):
    if not user.is_authenticated:
        return ""
    if user.is_superuser:
        return UserProfile.ROLE_ADMIN
    profile = getattr(user, "profile", None)
    return profile.role if profile else UserProfile.ROLE_CUSTOMER


def role_label(role):
    labels = dict(UserProfile.ROLE_CHOICES)
    return labels.get(role, "客户")


def is_admin(user):
    return get_user_role(user) == UserProfile.ROLE_ADMIN


def is_dispatcher(user):
    return get_user_role(user) == UserProfile.ROLE_DISPATCHER


def is_driver(user):
    return get_user_role(user) == UserProfile.ROLE_DRIVER


def is_customer(user):
    return get_user_role(user) == UserProfile.ROLE_CUSTOMER
