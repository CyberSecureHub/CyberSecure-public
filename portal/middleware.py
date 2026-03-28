# portal/middleware.py

from django.shortcuts import redirect
import time
from django.utils.deprecation import MiddlewareMixin
from portal.utils import get_client_ip
from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.http import HttpResponse

User = get_user_model()


# ============================================================
# FORCE LOGIN MIDDLEWARE (UPDATED WITH FULL PUBLIC WHITELIST)
# ============================================================

class ForceLoginMiddleware:
    """
    Redirect anonymous users trying to access /portal/* to login page.
    Allows registration, login, 2FA, password reset, and public pages.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):

        path = request.path

        # Allow ALL /accounts/* routes
        if path.startswith("/accounts/"):
            return self.get_response(request)

        # Allow 2FA pages
        if path.startswith("/accounts/2fa/") or path.startswith("/portal/2fa/"):
            return self.get_response(request)

        # ⭐ Allow home page
        if path == "/":
            return self.get_response(request)

        # ⭐ Allow catalog and all catalog subpages (corrected)
        if path.startswith("/catalog/") or path.startswith("/portal/catalog/"):
            return self.get_response(request)

        # ⭐ Allow service pages (if you use /services/)
        if path.startswith("/services/"):
            return self.get_response(request)

        # ⭐ Allow penetration, forensics, training pages
        if (
            path.startswith("/penetration/") or
            path.startswith("/forensics/") or
            path.startswith("/training/")
        ):
            return self.get_response(request)

        # ⭐ Allow service detail pages if they use /service/<id>/
        if path.startswith("/service/"):
            return self.get_response(request)

        # ⭐ Allow any other public pages you may have
        if path.startswith("/about/") or path.startswith("/contact/"):
            return self.get_response(request)

        # Protect all /portal/* routes
        if path.startswith("/portal/") and not request.user.is_authenticated:
            return redirect("/accounts/login/")

        return self.get_response(request)

