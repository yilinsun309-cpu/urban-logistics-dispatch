from django.contrib import messages
from django.contrib.auth import login
from django.shortcuts import redirect, render

from apps.customers.models import Customer

from .forms import CustomerRegistrationForm
from .models import UserProfile


def register(request):
    if request.method == "POST":
        form = CustomerRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            UserProfile.objects.get_or_create(
                user=user,
                defaults={
                    "role": UserProfile.ROLE_CUSTOMER,
                    "display_name": user.username,
                    "phone": form.cleaned_data["phone"],
                },
            )
            Customer.objects.get_or_create(
                user=user,
                defaults={
                    "name": user.username,
                    "phone": form.cleaned_data["phone"],
                    "city": form.cleaned_data["city"],
                    "district": form.cleaned_data["district"],
                    "default_address": form.cleaned_data["default_address"],
                },
            )
            messages.success(request, "注册成功，已自动登录。")
            login(request, user)
            return redirect("dashboard")
    else:
        form = CustomerRegistrationForm()
    return render(request, "registration/register.html", {"form": form})
