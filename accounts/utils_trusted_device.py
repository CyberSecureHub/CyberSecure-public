# accounts/utils_trusted_device.py
# Phase 23 — Package 4: Trusted Device Cookie Helpers

from datetime import timedelta

from django.conf import settings
from django.utils import timezone

from .models_trusted_device import TrustedDevice

TRUSTED_DEVICE_COOKIE_NAME = getattr(settings, "TWOFA_TRUSTED_COOKIE_NAME", "trusted_device")
TRUSTED_DEVICE_DAYS = getattr(settings, "TWOFA_TRUSTED_DAYS", 30)


def create_trusted_device(user, request, response):
    """
    Create a trusted device record and set a cookie on the response.
    """
    ua = request.META.get("HTTP_USER_AGENT", "")
    ua_hash = TrustedDevice.hash_user_agent(ua)
    token = TrustedDevice.generate_token()

    expires_at = timezone.now() + timedelta(days=TRUSTED_DEVICE_DAYS)

    TrustedDevice.objects.create(
        user=user,
        token=token,
        user_agent_hash=ua_hash,
        expires_at=expires_at,
        is_active=True,
    )

    max_age = TRUSTED_DEVICE_DAYS * 24 * 60 * 60
    response.set_cookie(
        TRUSTED_DEVICE_COOKIE_NAME,
        token,
        max_age=max_age,
        httponly=True,
        secure=getattr(settings, "SESSION_COOKIE_SECURE", False),
        samesite=getattr(settings, "SESSION_COOKIE_SAMESITE", "Lax"),
    )


def validate_trusted_device(request, user):
    """
    Check if the request has a valid trusted device cookie for this user.
    If valid, update last_used_at and return True.
    """
    token = request.COOKIES.get(TRUSTED_DEVICE_COOKIE_NAME)
    if not token:
        return False

    ua = request.META.get("HTTP_USER_AGENT", "")
    ua_hash = TrustedDevice.hash_user_agent(ua)

    try:
        device = TrustedDevice.objects.get(
            user=user,
            token=token,
            user_agent_hash=ua_hash,
            is_active=True,
        )
    except TrustedDevice.DoesNotExist:
        return False

    if device.expires_at < timezone.now():
        device.is_active = False
        device.save(update_fields=["is_active"])
        return False

    device.last_used_at = timezone.now()
    device.save(update_fields=["last_used_at"])
    return True
