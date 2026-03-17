# accounts/middleware_trusted_device.py
# Phase 23 — Package 4: Middleware to auto-verify 2FA for trusted devices

from django.contrib.auth.models import AnonymousUser

from .utils_trusted_device import validate_trusted_device


class TrustedDevice2FAMiddleware:
    """
    If a logged-in user has a valid trusted device cookie,
    mark their session as 2FA-verified.

    This should run BEFORE your 2FA-enforcement middleware.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        user = getattr(request, "user", None)

        if user and not isinstance(user, AnonymousUser) and user.is_authenticated:
            twofa_verified = request.session.get("twofa_verified", False)
            if not twofa_verified:
                if validate_trusted_device(request, user):
                    request.session["twofa_verified"] = True
                    request.session["twofa_required"] = False

        response = self.get_response(request)
        return response
