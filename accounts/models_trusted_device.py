# accounts/models_trusted_device.py
# Phase 23 — Package 4: Trusted Device Model

import uuid
import hashlib
from datetime import timedelta

from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class TrustedDevice(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="trusted_devices")
    token = models.CharField(max_length=64, unique=True)
    user_agent_hash = models.CharField(max_length=64)
    created_at = models.DateTimeField(auto_now_add=True)
    last_used_at = models.DateTimeField(auto_now=True)
    expires_at = models.DateTimeField()
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.user.username} — {self.token[:8]}..."

    @classmethod
    def generate_token(cls):
        return uuid.uuid4().hex + uuid.uuid4().hex

    @classmethod
    def hash_user_agent(cls, user_agent: str) -> str:
        return hashlib.sha256(user_agent.encode("utf-8")).hexdigest()

    @classmethod
    def default_expiry(cls):
        return timezone.now() + timedelta(days=30)
