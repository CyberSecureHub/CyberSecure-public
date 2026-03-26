# accounts/views_2fa.py
# Phase 22 — Step 2 + Phase 23 Packages 1, 3 & 4:
# 2FA Views with Audit Logging, Resend Throttle, Trusted Devices

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login   # ⭐ Needed to complete login
from django.shortcuts import redirect, render

from .utils_2fa import generate_code, store_code, send_code_email, verify_code
from .utils_2fa_logging import log_2fa_event
from .utils_2fa_throttle import can_resend_code, record_resend
from .utils_trusted_device import create_trusted_device


def send_two_factor_code(request):
    """
    Entry point for 2FA after a successful password login.
    NOTE: Must NOT require login, because user is not logged in yet.
    """
    # Retrieve user ID stored during login_view
    user_id = request.session.get("pending_2fa_user_id")
    if not user_id:
        return redirect("accounts:login")

    from django.contrib.auth import get_user_model
    User = get_user_model()
    user = User.objects.get(id=user_id)

    code = generate_code()
    store_code(user, code)
    send_code_email(user, code)

    log_2fa_event(request, user, "code_sent")

    request.session["twofa_required"] = True
    request.session["twofa_verified"] = False

    messages.info(
        request,
        "A security code has been sent to your email. "
        "Enter the code below to complete sign in."
    )
    return redirect("accounts:two_factor_challenge")


def two_factor_challenge(request):
    """
    2FA challenge view.
    NOTE: Must NOT require login, because login is completed AFTER code verification.
    """
    # Retrieve user ID stored during login_view
    user_id = request.session.get("pending_2fa_user_id")
    if not user_id:
        return redirect("accounts:login")

    from django.contrib.auth import get_user_model
    User = get_user_model()
    user = User.objects.get(id=user_id)

    if not request.session.get("twofa_required", False):
        default_redirect = getattr(settings, "LOGIN_REDIRECT_URL", "/")
        return redirect(default_redirect)

    if request.method == "POST":
        action = request.POST.get("action", "verify")

        # ---------------- RESEND ----------------
        if action == "resend":
            allowed, reason = can_resend_code(request)

            if not allowed:
                log_2fa_event(request, user, "code_resent")

                if reason == "cooldown":
                    messages.error(
                        request,
                        "You must wait a moment before requesting another code."
                    )
                elif reason == "limit_reached":
                    messages.error(
                        request,
                        "You have requested too many codes. "
                        "Please restart the login process."
                    )

                return render(request, "accounts/two_factor_challenge.html", {})

            code = generate_code()
            store_code(user, code)
            send_code_email(user, code)

            record_resend(request)
            log_2fa_event(request, user, "code_resent")

            messages.info(
                request,
                "A new security code has been sent to your email."
            )
            return render(request, "accounts/two_factor_challenge.html", {})

        # ---------------- VERIFY ----------------
        entered_code = request.POST.get("code", "").strip()
        result = verify_code(user, entered_code)

        if result["status"] == "expired":
            log_2fa_event(request, user, "code_expired")
            messages.error(
                request,
                "Your security code has expired. Please request a new code."
            )
            return render(request, "accounts/two_factor_challenge.html", {})

        if result["status"] == "invalid":
            log_2fa_event(request, user, "code_invalid")
            messages.error(
                request,
                "The code you entered is incorrect. Please try again."
            )
            return render(request, "accounts/two_factor_challenge.html", {})

        # ---------------- SUCCESS ----------------
        log_2fa_event(request, user, "code_verified")

        request.session["twofa_verified"] = True
        request.session["twofa_required"] = False

        # ⭐ COMPLETE THE LOGIN ⭐
        login(request, user)

        next_url = request.session.pop("twofa_next", None)
        if not next_url:
            next_url = getattr(settings, "LOGIN_REDIRECT_URL", "/")

        # Remember device?
        remember = request.POST.get("remember_device") == "on"

        # Build redirect response so we can attach cookie if needed
        response = redirect(next_url)

        if remember:
            create_trusted_device(user, request, response)

        messages.success(request, "Two-factor authentication complete.")
        return response

    return render(request, "accounts/two_factor_challenge.html", {})
