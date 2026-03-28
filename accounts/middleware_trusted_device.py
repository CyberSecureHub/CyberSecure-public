# accounts/middleware_trusted_device.py
# Phase 23 — Package 4: Middleware to auto-verify 2FA for trusted devices

from django.contrib.auth.models import AnonymousUser

from .utils_trusted_device import validate_trusted_device


class TrustedDevice2FAMiddleware:
    """
    If a logged-in user has a valid trusted device cookie,
    mark their session as 2FA-verified.

    IMPORTANT:
    - Never touch anonymous users
    - Never enforce 2FA here
    - Never redirect here
    - Only auto-verify AFTER login
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):

        user = getattr(request, "user", None)

        # ⭐ DO NOTHING for anonymous users
        if not user or isinstance(user, AnonymousUser) or not user.is_authenticated:
            return self.get_response(request)

        # ⭐ Only auto-verify 2FA for logged-in users
        twofa_verified = request.session.get("twofa_verified", False)

        if not twofa_verified:
            if validate_trusted_device(request, user):
                request.session["twofa_verified"] = True
                request.session["twofa_required"] = False

        return self.get_response(request)

