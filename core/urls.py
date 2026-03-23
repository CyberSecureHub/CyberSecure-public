"""
URL configuration for core project.
"""

from django.contrib import admin
from django.urls import path, include
from portal import views as portal_views
from django.contrib.auth import views as auth_views
from portal.admin_security_dashboard import admin_security_dashboard
from .views import home

urlpatterns = [
    path('admin/', admin.site.urls),

    # -------------------------------
    # Phase 20: Password Reset System
    # -------------------------------

    # Request reset email
    path(
        'accounts/password-reset/',
        auth_views.PasswordResetView.as_view(
            template_name='registration/password_reset_form.html',
            email_template_name='registration/password_reset_email.txt',
            subject_template_name='registration/password_reset_subject.txt',
            success_url='/accounts/password-reset/done/',
        ),
        name='password_reset',
    ),

    # "Email sent" confirmation page
    path(
        'accounts/password-reset/done/',
        auth_views.PasswordResetDoneView.as_view(
            template_name='registration/password_reset_done.html'
        ),
        name='password_reset_done',
    ),

    # Link from email → set new password
    path(
        'accounts/reset/<uidb64>/<token>/',
        auth_views.PasswordResetConfirmView.as_view(
            template_name='registration/password_reset_confirm.html'
        ),
        name='password_reset_confirm',
    ),

    # Final success page
    path(
        'accounts/reset/done/',
        auth_views.PasswordResetCompleteView.as_view(
            template_name='registration/password_reset_complete.html'
        ),
        name='password_reset_complete',
    ),

    # -------------------------------
    # Custom account system
    # -------------------------------
    path("accounts/", include("accounts.urls", namespace="accounts")),


    # Catalog + Orders apps
    path('catalog/', include('catalog.urls')),
    path('orders/', include('orderapp.urls')),

    # Portal
    path('portal/', include('portal.urls')),
    
    # Home page
    path('', home, name='home'),

    # Stripe webhook
    path('stripe/webhook/', portal_views.stripe_webhook, name='stripe_webhook'),
    
    # Admin security dashboard
    path(
    "admin/security-dashboard/",
    admin_security_dashboard,
    name="admin_security_dashboard",
),

]



