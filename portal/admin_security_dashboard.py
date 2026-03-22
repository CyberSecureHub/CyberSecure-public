from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import render

from .security_dashboard_service import get_security_dashboard_context


@staff_member_required
def admin_security_dashboard(request):
    context = get_security_dashboard_context()
    context["total_login_failures"] = context.get("total_login_failures", 0)
    return render(request, "portal/admin_security_dashboard.html", context)
