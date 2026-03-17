from django.http import HttpResponseForbidden
from django.utils.http import url_has_allowed_host_and_scheme
from django.conf import settings
from django.utils import timezone
from datetime import timedelta
from django.conf import settings
from .models import LoginAttempt
from portal.models import PasswordResetLog


def require_admin(user):
    """Return True if user is in Admin group."""
    return user.is_authenticated and user.groups.filter(name="Admin").exists()


def admin_or_403(request):
    """Raise 403 if user is not admin."""
    if not require_admin(request.user):
        return HttpResponseForbidden("Access denied. Admins only.")
    return None

def get_safe_next_url(request, default="/portal/"):
    next_url = request.GET.get("next") or request.POST.get("next")
    if next_url and url_has_allowed_host_and_scheme(
        url=next_url,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return next_url
    return default


LOCKOUT_THRESHOLD = getattr(settings, "SECURITY_LOCKOUT_THRESHOLD", 5)
LOCKOUT_WINDOW_MINUTES = getattr(settings, "SECURITY_LOCKOUT_WINDOW_MINUTES", 15)

def get_client_ip(request):
    xff = request.META.get("HTTP_X_FORWARDED_FOR")
    if xff:
        return xff.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR")


def is_account_locked(username: str) -> bool:
    if not username:
        return False
    window_start = timezone.now() - timedelta(minutes=LOCKOUT_WINDOW_MINUTES)
    recent_failures = LoginAttempt.objects.filter(
        username__iexact=username,
        success=False,
        timestamp__gte=window_start,
    ).count()
    return recent_failures >= LOCKOUT_THRESHOLD


def record_login_attempt(request, username: str, user, success: bool, failure_reason: str = ""):
    from .utils import get_client_ip  # safe self-import pattern if needed
    ip = get_client_ip(request)
    ua = request.META.get("HTTP_USER_AGENT", "")
    LoginAttempt.objects.create(
        user=user,
        username=username or "",
        ip_address=ip,
        user_agent=ua,
        success=success,
        failure_reason=failure_reason or "",
    )

def log_password_reset_event(request, user, email, event: str):
    PasswordResetLog.objects.create(
        user=user,
        email=email or "",
        event=event,
        ip_address=get_client_ip(request),
        user_agent=request.META.get("HTTP_USER_AGENT", ""),
    )

