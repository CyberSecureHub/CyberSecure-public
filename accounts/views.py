# accounts/views.py

from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.contrib.auth.models import User, Group
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout

from portal.utils import is_account_locked, record_login_attempt, get_safe_next_url


def index(request):
    return HttpResponse("Hello from accounts!")


def register(request):
    print("RESISTER VIEW EXECUTED") # DEBUG
    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")

        # Basic validation
        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already taken.")
            return redirect("accounts:register")

        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already registered.")
            return redirect("accounts:register")

        # Create user
        user = User.objects.create_user(username=username, email=email, password=password)
        user.save()

        # Assign new users to Customer group
        try:
            customer_group = Group.objects.get(name="Customer")
            user.groups.add(customer_group)
        except Group.DoesNotExist:
            messages.error(request, "Customer group does not exist. Please create it in /admin/.")
            return redirect("accounts:register")

        messages.success(request, "Account created successfully. Please log in.")
        return redirect("accounts:login")

    return render(request, "accounts/register.html")


def login_view(request):
    """
    Phase 22 — Updated login flow with 2FA integration.

    - Validates username/password
    - Does NOT fully log the user in yet
    - Stores user ID in session for 2FA
    - Redirects to /accounts/2fa/send/
    """
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")

        # 1. Check lockout
        if is_account_locked(username):
            messages.error(request, "This account is temporarily locked due to too many failed login attempts.")
            record_login_attempt(
                request,
                username=username,
                user=None,
                success=False,
                failure_reason="account_locked",
            )
            return render(request, "accounts/login.html", {"username": username})

        # 2. Authenticate
        user = authenticate(request, username=username, password=password)

        if user is None:
            messages.error(request, "Invalid username or password.")
            record_login_attempt(
                request,
                username=username,
                user=None,
                success=False,
                failure_reason="invalid_credentials",
            )
            return render(request, "accounts/login.html", {"username": username})

        # 3. Password correct → DO NOT LOG IN YET
        #    Store user ID for 2FA
        request.session["pending_2fa_user_id"] = user.id

        # Store next URL (if any)
        next_url = get_safe_next_url(request)
        request.session["twofa_next"] = next_url

        # Log successful password entry (but not full login)
        record_login_attempt(
            request,
            username=username,
            user=user,
            success=True,
        )

        # Redirect to 2FA send view
        return redirect("accounts:send_two_factor_code")

    return render(request, "accounts/login.html")


def logout_view(request):
    logout(request)
    return redirect("accounts:login")

