from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.db import IntegrityError
from django.db.models.deletion import ProtectedError, RestrictedError
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from apps.accounts.roles import get_user_role


class RoleRequiredMixin:
    allowed_roles = []

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return super().dispatch(request, *args, **kwargs)
        if self.allowed_roles and get_user_role(request.user) not in self.allowed_roles:
            messages.error(request, "当前身份没有权限访问该页面。")
            return redirect("dashboard")
        return super().dispatch(request, *args, **kwargs)


class LogisticsListView(LoginRequiredMixin, ListView):
    template_name = "crud/list.html"
    paginate_by = 20
    page_title = ""
    create_url_name = ""
    fields = []

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(
            {
                "page_title": self.page_title,
                "create_url_name": self.create_url_name,
                "fields": self.fields,
            }
        )
        return context


class LogisticsDetailView(LoginRequiredMixin, DetailView):
    template_name = "crud/detail.html"
    page_title = ""
    fields = []
    update_url_name = ""
    delete_url_name = ""

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(
            {
                "page_title": self.page_title,
                "fields": self.fields,
                "update_url_name": self.update_url_name,
                "delete_url_name": self.delete_url_name,
            }
        )
        return context


class LogisticsCreateView(LoginRequiredMixin, CreateView):
    template_name = "crud/form.html"
    page_title = ""
    success_url_name = ""

    def get_success_url(self):
        return reverse_lazy(self.success_url_name)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = self.page_title
        return context


class LogisticsUpdateView(LogisticsCreateView, UpdateView):
    pass


class LogisticsDeleteView(LoginRequiredMixin, DeleteView):
    template_name = "crud/confirm_delete.html"
    page_title = "确认删除"
    success_url_name = ""
    protected_message = "该记录已经被业务数据引用，不能删除。"

    def get_success_url(self):
        return reverse_lazy(self.success_url_name)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = self.page_title
        return context

    def form_valid(self, form):
        try:
            response = super().form_valid(form)
        except (ProtectedError, RestrictedError, IntegrityError):
            messages.error(self.request, self.protected_message)
            if hasattr(self.object, "get_absolute_url"):
                return redirect(self.object.get_absolute_url())
            return redirect(self.get_success_url())
        messages.success(self.request, "删除成功。")
        return response
