from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.views import LoginView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.shortcuts import render
from django.urls import reverse, reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView
from django.utils import timezone
from datetime import timedelta
from data.cv import CV
from .forms import _audit, IncidentForm, SecureAuthenticationForm
from .models import AuditEvent, Incident, LoginAttempt


def home(request):
    return render(request, "home.html", {"cv": CV})


class SecureLoginView(LoginView):
    template_name = "registration/login.html"
    authentication_form = SecureAuthenticationForm

    def dispatch(self, request, *args, **kwargs):
        if request.method == "POST":
            username = (request.POST.get("username") or "").strip()[:150]
            ip_address = request.META.get("REMOTE_ADDR") or None
            recent = LoginAttempt.objects.filter(
                username__iexact=username,
                ip_address=ip_address,
                successful=False,
                created_at__gte=timezone.now() - timedelta(minutes=15),
            ).count()
            if recent >= 5:
                return render(request, self.template_name, {
                    "rate_limited": True,
                    "next": request.POST.get("next", ""),
                }, status=429)
        return super().dispatch(request, *args, **kwargs)


class OwnedIncidentsMixin(LoginRequiredMixin):
    def get_queryset(self):
        queryset = Incident.objects.all()
        if not self.request.user.is_staff:
            queryset = queryset.filter(created_by=self.request.user)
        return queryset

class IncidentListView(OwnedIncidentsMixin, ListView):
    model = Incident
    template_name = "incidents/list.html"
    context_object_name = "incidents"
    paginate_by = 10

class IncidentDetailView(OwnedIncidentsMixin, DetailView):
    model = Incident
    template_name = "incidents/detail.html"
    context_object_name = "incident"

class IncidentCreateView(LoginRequiredMixin, CreateView):
    model = Incident
    form_class = IncidentForm
    template_name = "incidents/form.html"

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        response = super().form_valid(form)
        _audit(self.request, self.request.user, "INCIDENT_CREATED", self.object.reference)
        messages.success(self.request, "Your incident has been recorded.")
        return response

    def get_success_url(self):
        return reverse("incidents:detail", kwargs={"pk": self.object.pk})


class IncidentDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Incident
    template_name = "incidents/confirm_delete.html"
    success_url = reverse_lazy("incidents:list")
    http_method_names = ["get", "post", "head", "options"]

    def test_func(self):
        return self.request.user.is_staff

    def get_queryset(self):
        if self.request.user.is_staff:
            return Incident.objects.all()
        return Incident.objects.none()

    def form_valid(self, form):
        _audit(self.request, self.request.user, "INCIDENT_DELETED", self.object.reference)
        messages.success(self.request, "The incident was deleted.")
        return super().form_valid(form)


class AdminDashboardView(LoginRequiredMixin, UserPassesTestMixin, ListView):
    template_name = "incidents/admin_dashboard.html"
    context_object_name = "users"
    model = get_user_model()
    paginate_by = 20

    def test_func(self):
        return self.request.user.is_staff

    def get_queryset(self):
        return get_user_model().objects.order_by("username")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["audit_events"] = AuditEvent.objects.select_related("actor")[:30]
        context["incident_count"] = Incident.objects.count()
        return context
