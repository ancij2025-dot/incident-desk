from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.core.exceptions import ValidationError
from django.utils import timezone
from datetime import timedelta
from .models import AuditEvent, Incident, LoginAttempt


def _client_ip(request):
    return request.META.get("REMOTE_ADDR") or None


def _audit(request, actor, action, target_reference=""):
    AuditEvent.objects.create(
        actor=actor,
        action=action,
        target_reference=str(target_reference)[:80],
        ip_address=_client_ip(request),
    )


class SecureAuthenticationForm(AuthenticationForm):
    def clean(self):
        username = (self.data.get("username") or "").strip()[:150]
        ip_address = _client_ip(self.request)
        recent_failures = LoginAttempt.objects.filter(
            username__iexact=username,
            ip_address=ip_address,
            successful=False,
            created_at__gte=timezone.now() - timedelta(minutes=15),
        ).count()
        if recent_failures >= 5:
            raise ValidationError("Trop de tentatives. Réessayez dans 15 minutes.")

        try:
            cleaned = super().clean()
        except ValidationError:
            LoginAttempt.objects.create(
                username=username,
                ip_address=ip_address,
                successful=False,
            )
            _audit(self.request, None, "LOGIN_FAILED", username)
            raise

        LoginAttempt.objects.create(
            username=username,
            ip_address=ip_address,
            successful=True,
        )
        _audit(self.request, self.get_user(), "LOGIN_SUCCESS", username)
        return cleaned

class IncidentForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["severity"].required = False
        self.fields["severity"].initial = "moyenne"

    class Meta:
        model = Incident
        # Ownership is never accepted from the browser.
        fields = ["title", "description", "severity"]
        widgets = {
            "title": forms.TextInput(attrs={"placeholder": "A short, descriptive title", "autofocus": True}),
            "description": forms.Textarea(attrs={"rows": 8, "placeholder": "What happened? Include synthetic details only."}),
            "severity": forms.Select(),
        }
        help_texts = {
            "title": "3–150 characters.",
            "description": "10–5,000 characters. Use plain text; do not enter passwords or personal data.",
            "severity": "Select the impact level that best describes this synthetic report.",
        }
