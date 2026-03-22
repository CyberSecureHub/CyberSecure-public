# accounts/utils_2fa.py
# Phase 22 — Step 1: Centralized 2FA Helper Module

import random
from django.core.cache import cache
from django.core.mail import send_mail
from django.conf import settings

# 2-minute expiration (120 seconds)
CODE_TTL_SECONDS = 120


def generate_code():
    """
    Generate a zero-padded 6-digit numeric code.
    Example: '042199'
    """
    return f"{random.randint(0, 999999):06d}"


def store_code(user, code):
    """
    Store the 2FA code in Django's cache with a strict 2-minute TTL.
    Overwrites any existing code for this user.
    """
    cache_key = f"2fa:{user.id}"
    cache.set(cache_key, code, CODE_TTL_SECONDS)


def get_stored_code(user):
    """
    Retrieve the stored 2FA code for the user.
    Returns None if expired or missing.
    """
    cache_key = f"2fa:{user.id}"
    return cache.get(cache_key)


def send_code_email(user, code):
    """
    Send the 2FA code to the user's email address.
    Uses the project's configured email backend.
    """
    if not user.email:
        return False

    subject = "Your CyberSecure 2FA Code"
    message = (
        f"Your one-time security code is: {code}\n\n"
        f"This code expires in 2 minutes."
    )
    from_email = getattr(settings, "DEFAULT_FROM_EMAIL", None)

    send_mail(
        subject=subject,
        message=message,
        from_email=from_email,
        recipient_list=[user.email],
        fail_silently=False,  # <-- IMPORTANT FIX
    )
    return True


def verify_code(user, entered_code):
    """
    Compare the entered code with the stored code.
    Returns a dict describing the result:

        {"status": "ok"}        — correct code
        {"status": "expired"}   — no code found (expired or never sent)
        {"status": "invalid"}   — wrong code
    """
    stored = get_stored_code(user)

    if stored is None:
        return {"status": "expired"}

    if entered_code.strip() != stored:
        return {"status": "invalid"}

    return {"status": "ok"}
