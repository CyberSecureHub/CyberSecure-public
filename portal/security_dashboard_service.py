# portal/security_dashboard_service.py

from datetime import timedelta
from django.utils import timezone

from .models import LoginAttempt, PasswordResetLog
from accounts.models_2fa import TwoFactorAuditLog
from accounts.models_trusted_device import TrustedDevice


def get_security_dashboard_context():
    now = timezone.now()
    since = now - timedelta(days=7)

    recent_login_failures = (
        LoginAttempt.objects
        .filter(success=False, timestamp__gte=since)
        .order_by("-timestamp")[:20]
    )

    recent_2fa_events = (
        TwoFactorAuditLog.objects
        .filter(timestamp__gte=since)
        .order_by("-timestamp")[:20]
    )

    recent_password_resets = (
        PasswordResetLog.objects
        .filter(timestamp__gte=since)
        .order_by("-timestamp")[:20]
    )

    active_trusted_devices = (
        TrustedDevice.objects
        .filter(is_active=True, expires_at__gte=now)
        .order_by("-last_used_at")[:20]
    )

    context = {
        "since": since,
        "now": now,
        "recent_login_failures": recent_login_failures,
        "recent_2fa_events": recent_2fa_events,
        "recent_password_resets": recent_password_resets,
        "active_trusted_devices": active_trusted_devices,
        "total_login_failures": LoginAttempt.objects.filter(
            success=False, timestamp__gte=since
        ).count(),
        "total_login_successes": LoginAttempt.objects.filter(
            success=True, timestamp__gte=since
        ).count(),
        "total_2fa_failures": TwoFactorAuditLog.objects.filter(
            event_type__in=["code_invalid", "code_expired"],
            timestamp__gte=since,
        ).count(),
        "total_2fa_successes": TwoFactorAuditLog.objects.filter(
            event_type="code_verified",
            timestamp__gte=since,
        ).count(),
        "total_password_resets": recent_password_resets.count(),
        "total_active_trusted_devices": active_trusted_devices.count(),
    }
    return context
