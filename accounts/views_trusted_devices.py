# accounts/views_trusted_devices.py
# Phase 23 — Trusted Device Revocation UI (POST-only + CSRF protected)

from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages

from .models_trusted_device import TrustedDevice


@login_required
def trusted_devices_list(request):
    """
    Show all trusted devices for the logged-in user.
    """
    devices = TrustedDevice.objects.filter(user=request.user).order_by("-created_at")
    return render(request, "accounts/trusted_devices.html", {"devices": devices})


@login_required
def revoke_trusted_device(request, device_id):
    """
    Revoke a single trusted device.
    POST-only for security.
    """
    if request.method != "POST":
        messages.error(request, "Invalid request method.")
        return redirect("trusted_devices")

    device = get_object_or_404(TrustedDevice, id=device_id, user=request.user)
    device.is_active = False
    device.save(update_fields=["is_active"])

    messages.success(request, "Trusted device revoked.")
    return redirect("trusted_devices")


@login_required
def revoke_all_trusted_devices(request):
    """
    Revoke ALL trusted devices for the user.
    POST-only for security.
    """
    if request.method != "POST":
        messages.error(request, "Invalid request method.")
        return redirect("trusted_devices")

    TrustedDevice.objects.filter(user=request.user, is_active=True).update(is_active=False)

    messages.success(request, "All trusted devices have been revoked.")
    return redirect("trusted_devices")

