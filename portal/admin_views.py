from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import render

def is_admin(user):
    return user.groups.filter(name="Admin").exists()

@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
    return render(request, "portal/admin_dashboard.html")
