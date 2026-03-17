# accounts/models_2fa.py
# Phase 23 — Package 1: 2FA Audit Log Model

from django.db import models
from django.contrib.auth.models import User


class TwoFactorAuditLog(models.Model):
    EVENT_CHOICES = [
        ("code_sent", "2FA code sent"),
        ("code_resent", "2FA code resent"),
        ("code_verified", "2FA code verified"),
        ("code_invalid", "Invalid 2FA code"),
        ("code_expired", "Expired 2FA code"),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    event_type = models.CharField(max_length=32, choices=EVENT_CHOICES)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} — {self.event_type} — {self.timestamp}"
