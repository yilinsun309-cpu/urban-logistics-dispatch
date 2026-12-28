from .roles import get_user_role, role_label


def current_role(request):
    role = get_user_role(request.user)
    return {
        "current_role": role,
        "current_role_label": role_label(role) if role else "",
    }
