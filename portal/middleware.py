from django.shortcuts import redirect
import time
from django.utils.deprecation import MiddlewareMixin
from portal.utils import get_client_ip
from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.http import HttpResponse


class ForceLoginMiddleware: 
    """
    Redirect anonymous users trying to access /portal/* to login page.
    Allows 2FA flow and password reset flow to work without interference.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):

        # Debug: confirm middleware is running for each request
        print("ForceLoginMiddleware ACTIVE:", request.path)

        path = request.path

        # Allow 2FA page
        if path.startswith("/portal/2fa/"):
            return self.get_response(request)

        # Allow Django's password reset system
        if (
            path.startswith("/accounts/password-reset/") or
            path.startswith("/accounts/reset/")
        ):
            return self.get_response(request)

        # Protect all /portal/* routes
        if path.startswith("/portal/") and not request.user.is_authenticated:
            return redirect("/accounts/login/")

        return self.get_response(request)


User = get_user_model()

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


RATE_LIMIT = 20          # requests
RATE_WINDOW = 60         # seconds

class RateLimitMiddleware(MiddlewareMixin):
    def process_request(self, request):
        ip = get_client_ip(request)
        key = f"rl:{ip}"
        count = cache.get(key, 0)

        if count >= RATE_LIMIT:
            return HttpResponse("Too many requests. Slow down.", status=429)
        
        cache.set(key, count + 1, RATE_WINDOW)
