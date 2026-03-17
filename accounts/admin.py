# accounts/admin.py
# Phase 23 — Package 2: 2FA Admin Panel

from django.contrib import admin
from django.contrib.auth.models import User

from .models_2fa import TwoFactorAuditLog
from .models_trusted_device import TrustedDevice  

# If you already have other admin registrations in this file,
# keep them and just add the class + register call below.


@admin.register(TwoFactorAuditLog)
class TwoFactorAuditLogAdmin(admin.ModelAdmin):
    """
    Admin panel for viewing 2FA activity.

    This is your primary observation console during pentesting:
    - See who requested codes
    - See who failed / succeeded
    - See IPs and user agents
    - See timing and patterns
    """

    list_display = (
        "user",
        "event_type",
        "ip_address",
        "timestamp",
    )
    list_filter = (
        "event_type",
        "timestamp",
    )
    search_fields = (
        "user__username",
        "ip_address",
        "user_agent",
    )
    readonly_fields = (
        "user",
        "event_type",
        "ip_address",
        "user_agent",
        "timestamp",
    )
    ordering = ("-timestamp",)

    fieldsets = (
        (None, {
            "fields": ("user", "event_type", "timestamp"),
        }),
        ("Request Metadata", {
            "fields": ("ip_address", "user_agent"),
        }),
    )
    
# accounts/admin.py
# Phase 23 — Trusted Device Admin Panel

@admin.register(TrustedDevice)
class TrustedDeviceAdmin(admin.ModelAdmin):
    """
    Admin panel for viewing and managing trusted devices.
    This is essential for pentesting and understanding how
    trusted device cookies behave over time.
    """

    list_display = (
        "user",
        "token_short",
        "is_active",
        "created_at",
        "last_used_at",
        "expires_at",
    )

    list_filter = (
        "is_active",
        "created_at",
        "expires_at",
    )

    search_fields = (
        "user__username",
        "token",
        "user_agent_hash",
    )

    readonly_fields = (
        "user",
        "token",
        "user_agent_hash",
        "created_at",
        "last_used_at",
        "expires_at",
    )

    ordering = ("-created_at",)

    fieldsets = (
        ("Device Identity", {
            "fields": ("user", "token", "user_agent_hash"),
        }),
        ("Status", {
            "fields": ("is_active",),
        }),
        ("Timestamps", {
            "fields": ("created_at", "last_used_at", "expires_at"),
        }),
    )

    def token_short(self, obj):
        return obj.token[:12] + "..."
    token_short.short_description = "Token"

