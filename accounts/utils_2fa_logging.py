# accounts/utils_2fa_logging.py
# Phase 23 — Package 1: Logging helper for 2FA events

from .models_2fa import TwoFactorAuditLog


def log_2fa_event(request, user, event_type):
    """
    Record a 2FA event with IP + User-Agent.
    """
    ip = request.META.get("REMOTE_ADDR")
    ua = request.META.get("HTTP_USER_AGENT", "")

    TwoFactorAuditLog.objects.create(
        user=user,
        event_type=event_type,
        ip_address=ip,
        user_agent=ua,
    )
