# portal/views_security_dashboard.py

from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import render

from .security_dashboard_service import get_security_dashboard_context


def staff_required(user):
    return user.is_staff


@login_required
@user_passes_test(staff_required)
def security_dashboard(request):
    context = get_security_dashboard_context()
    return render(request, "portal/security_dashboard.html", context)
