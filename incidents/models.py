from django.conf import settings
from django.core.validators import MinLengthValidator
from django.db import models

class Incident(models.Model):
    SEVERITY_CHOICES = [
        ("faible", "Faible"),
        ("moyenne", "Moyenne"),
        ("haute", "Haute"),
        ("critique", "Critique"),
    ]
    STATUS_CHOICES = [
        ("ouvert", "Ouvert"),
        ("en_cours", "En cours"),
        ("resolu", "Résolu"),
    ]
    title = models.CharField(max_length=150, validators=[MinLengthValidator(3)])
    description = models.TextField(max_length=5000, validators=[MinLengthValidator(10)])
    severity = models.CharField("gravité", max_length=10, choices=SEVERITY_CHOICES, default="moyenne")
    status = models.CharField("statut", max_length=10, choices=STATUS_CHOICES, default="ouvert")
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="incidents")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at", "-pk"]
        indexes = [models.Index(fields=["created_by", "-created_at"], name="incident_owner_created_idx")]

    @property
    def reference(self):
        return f"INC-{self.pk:04d}"

    def __str__(self):
        return f"{self.reference}: {self.title}"


class AuditEvent(models.Model):
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="incident_audit_events",
    )
    action = models.CharField(max_length=40)
    target_reference = models.CharField(max_length=80, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-pk"]


class LoginAttempt(models.Model):
    username = models.CharField(max_length=150)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    successful = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(
                fields=["username", "ip_address", "successful", "created_at"],
                name="login_attempt_window_idx",
            )
        ]
