# accounts/utils_2fa_throttle.py
# Phase 23 — Package 3: 2FA Resend Throttle

import time
from django.conf import settings


# Default throttle settings (can be overridden in settings.py)
TWOFA_RESEND_COOLDOWN = getattr(settings, "TWOFA_RESEND_COOLDOWN", 30)  # seconds
TWOFA_MAX_RESENDS = getattr(settings, "TWOFA_MAX_RESENDS", 3)


def can_resend_code(request):
    """
    Returns True if the user is allowed to resend the 2FA code.
    Enforces:
    - Cooldown window
    - Maximum resends per session
    """

    now = time.time()

    last_resend = request.session.get("twofa_last_resend", 0)
    resend_count = request.session.get("twofa_resend_count", 0)

    # Cooldown check
    if now - last_resend < TWOFA_RESEND_COOLDOWN:
        return False, "cooldown"

    # Max resend check
    if resend_count >= TWOFA_MAX_RESENDS:
        return False, "limit_reached"

    return True, "ok"


def record_resend(request):
    """
    Updates session counters after a successful resend.
    """
    now = time.time()
    request.session["twofa_last_resend"] = now
    request.session["twofa_resend_count"] = request.session.get("twofa_resend_count", 0) + 1
