# accounts/urls.py

from django.urls import path
from . import views
from .password_reset_views import (
    LoggedPasswordResetView,
    LoggedPasswordResetConfirmView,
    LoggedPasswordResetCompleteView,
)
from django.contrib.auth.views import PasswordResetDoneView

# NEW IMPORT for Phase 22
from . import views_2fa

# Import views for trusted devices (Phase 23)
from . import views_trusted_devices 

app_name = "accounts"

urlpatterns = [
    # ❌ REMOVED: path('', views.index, name='index'),
    # This was overriding the homepage and causing the hang.

    # Authentication
    path("register/", views.register, name="register"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),

    # Password Reset (Phase 21)
    path("password-reset/", LoggedPasswordResetView.as_view(), name="password_reset"),
    path("password-reset/done/", PasswordResetDoneView.as_view(), name="password_reset_done"),
    path("reset/<uidb64>/<token>/", LoggedPasswordResetConfirmView.as_view(), name="password_reset_confirm"),
    path("reset/done/", LoggedPasswordResetCompleteView.as_view(), name="password_reset_complete"),

    # Two-Factor Authentication (Phase 22)
    path("2fa/send/", views_2fa.send_two_factor_code, name="send_two_factor_code"),
    path("2fa/verify/", views_2fa.two_factor_challenge, name="two_factor_challenge"),
    
    # Trusted Devices (Phase 23)
    path("trusted-devices/", views_trusted_devices.trusted_devices_list, name="trusted_devices"),
    path("trusted-devices/revoke/<int:device_id>/", views_trusted_devices.revoke_trusted_device, name="revoke_trusted_device"),
    path("trusted-devices/revoke-all/", views_trusted_devices.revoke_all_trusted_devices, name="revoke_all_trusted_devices"),
]


