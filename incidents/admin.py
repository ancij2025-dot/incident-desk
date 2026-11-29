from django.contrib import admin
from .models import AuditEvent, Incident, LoginAttempt

@admin.register(Incident)
class IncidentAdmin(admin.ModelAdmin):
    list_display = ["id", "title", "severity", "status", "created_by", "created_at"]
    list_select_related = ["created_by"]
    search_fields = ["title", "created_by__username"]
    readonly_fields = ["created_by", "created_at"]

    def save_model(self, request, obj, form, change):
        if not change:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)


@admin.register(AuditEvent)
class AuditEventAdmin(admin.ModelAdmin):
    list_display = ["action", "actor", "target_reference", "ip_address", "created_at"]
    list_select_related = ["actor"]
    readonly_fields = ["actor", "action", "target_reference", "ip_address", "created_at"]

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(LoginAttempt)
class LoginAttemptAdmin(admin.ModelAdmin):
    list_display = ["username", "ip_address", "successful", "created_at"]
    readonly_fields = ["username", "ip_address", "successful", "created_at"]

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False
