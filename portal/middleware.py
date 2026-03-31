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
# FORCE LOGIN MIDDLEWARE (FIXED + SAFE)
# ============================================================

class ForceLoginMiddleware:
    """
    Redirect anonymous users trying to access /portal/* to login page.
    Allows registration, login, 2FA, password reset, and all public pages.
    Prevents redirect loops and template-rendering lockups.
    """

    PUBLIC_PATHS = (
        "/",                    # homepage
        "/accounts/",           # login, register, password reset
        "/accounts/2fa/",
        "/portal/2fa/",
        "/catalog/",
        "/services/",
        "/penetration/",
        "/forensics/",
        "/training/",
        "/service/",
        "/about/",
        "/contact/",
        "/static/",             # IMPORTANT: allow static files
        "/favicon.ico",         # browsers request this automatically
    )

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):

        path = request.path

        # Allow all public paths
        for prefix in self.PUBLIC_PATHS:
            if path.startswith(prefix):
                return self.get_response(request)

        # Protect portal routes
        if path.startswith("/portal/") and not request.user.is_authenticated:
            return redirect("/accounts/login/")

        return self.get_response(request)



# ============================================================
# REQUEST LOGGING MIDDLEWARE
# ============================================================

class RequestLoggingMiddleware(MiddlewareMixin):
    def process_request(self, request):
        request._start_time = time.time()

    def process_response(self, request, response):
        try:
            ip = get_client_ip(request)
            user = request.user if request.user.is_authenticated else None
            path = request.path
            method = request.method
            status = response.status_code
            duration = round((time.time() - getattr(request, "_start_time", time.time())) * 1000, 2)

            print(
                f"[REQ] {method} {path} | {status} | {ip} | "
                f"user={user} | {duration}ms"
            )
        except Exception:
            pass

        return response



# ============================================================
# SAFE RATE LIMIT MIDDLEWARE
# ============================================================

RATE_LIMIT = 10          # failed login attempts allowed
RATE_WINDOW = 60         # seconds

class RateLimitMiddleware(MiddlewareMixin):
    """
    SAFE VERSION:
    - Never rate-limits admin
    - Never rate-limits authenticated users
    - Only rate-limits anonymous POST requests to /accounts/login/
    - Prevents lockouts during normal browsing
    """

    def process_request(self, request):
        path = request.path

        # 1. Never rate-limit admin
        if path.startswith("/admin/"):
            return None

        # 2. Never rate-limit authenticated users
        if request.user.is_authenticated:
            return None

        # 3. Only rate-limit anonymous POST login attempts
        if path == "/accounts/login/" and request.method == "POST":
            ip = get_client_ip(request)
            key = f"rl:{ip}"
            count = cache.get(key, 0)

            if count >= RATE_LIMIT:
                return HttpResponse("Too many failed login attempts. Try again later.", status=429)

            cache.set(key, count + 1, RATE_WINDOW)

        return None

