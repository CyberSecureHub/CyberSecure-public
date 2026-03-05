from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.contrib.auth.models import User, Group
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout


def index(request):
    return HttpResponse("Hello from accounts!")


def register(request):
    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")

        # Basic validation
        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already taken.")
            return redirect("register")

        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already registered.")
            return redirect("register")

        # Create user
        user = User.objects.create_user(username=username, email=email, password=password)
        user.save()

        # ⭐ Assign new users to Customer group
        try:
            customer_group = Group.objects.get(name="Customer")
            user.groups.add(customer_group)
        except Group.DoesNotExist:
            messages.error(request, "Customer group does not exist. Please create it in /admin/.")
            return redirect("register")

        messages.success(request, "Account created successfully. Please log in.")
        return redirect("login")

    return render(request, "accounts/register.html")


def login_view(request):
    # If user is already logged in, send them to dashboard
    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect("dashboard")
        else:
            messages.error(request, "Invalid username or password.")
            return redirect("login")

    return render(request, "accounts/login.html")


def logout_view(request):
    logout(request)
    return redirect("login")
