from django.http import HttpResponseForbidden
from django.utils.http import url_has_allowed_host_and_scheme
from django.conf import settings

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
