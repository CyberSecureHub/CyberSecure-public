from django.conf import settings
from django.db import models
from django.utils import timezone
from django.contrib.auth import get_user_model

class UserProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile"
    )

    # NEW FIELD — Manager Role
    role = models.CharField(
        max_length=50,
        choices=[
            ("customer", "Customer"),
            ("penetration_manager", "Penetration Manager"),
            ("forensics_manager", "Forensics Manager"),
            ("training_manager", "Training Manager"),
        ],
        default="customer",
    )

    phone = models.CharField(max_length=20, blank=True)
    address = models.CharField(max_length=255, blank=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    zipcode = models.CharField(max_length=20, blank=True)

    def __str__(self):
        return f"Profile for {self.user.username}"



class CatalogItem(models.Model):
    CATEGORY_CHOICES = [
        ("penetration", "Penetration Services"),
        ("forensics", "Forensic Services"),
        ("training", "Training & Certification"),
    ]

    TIER_CHOICES = [
        ("enterprise", "Enterprise"),
        ("advanced", "Advanced"),
        ("popular", "Popular"),
    ]

    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.IntegerField(default=0)

    category = models.CharField(
        max_length=50,
        choices=CATEGORY_CHOICES,
        default="penetration"
    )

    # NEW FIELD — Tier system (Phase C)
    tier = models.CharField(
        max_length=20,
        choices=TIER_CHOICES,
        default="popular",   # ← Your chosen default
    )

    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.name


class Order(models.Model):
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("paid", "Paid"),
        ("shipped", "Shipped"),
        ("completed", "Completed"),
        ("cancelled", "Cancelled"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="orders",
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="pending",
    )
    total_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
    )
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"Order #{self.id} for {self.user.username}"

    def recalculate_total(self):
        total = sum(
            item.price * item.quantity
            for item in self.items.all()
        )
        self.total_price = total
        self.save()


class OrderItem(models.Model):
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="items",
    )
    catalog_item = models.ForeignKey(
        CatalogItem,
        on_delete=models.PROTECT,
        related_name="order_items",
    )
    quantity = models.PositiveIntegerField(default=1)
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
    )

    def __str__(self):
        return f"{self.quantity} x {self.catalog_item.name} (Order #{self.order.id})"

User = get_user_model()

class LoginAttempt(models.Model):
    user = models.ForeignKey(
        User, null=True, blank=True, on_delete=models.SET_NULL,
        related_name="login_attempts"
    )
    username = models.CharField(max_length=150, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    timestamp = models.DateTimeField(default=timezone.now)
    success = models.BooleanField(default=False)
    failure_reason = models.CharField(max_length=255, blank=True)

    def __str__(self):
        status = "SUCCESS" if self.success else "FAIL"
        return f"{self.username or self.user} @ {self.timestamp} ({status})"


class PasswordResetLog(models.Model):
    user = models.ForeignKey(
        User, null=True, blank=True, on_delete=models.SET_NULL,
        related_name="password_reset_logs"
    )
    email = models.EmailField(blank=True)
    event = models.CharField(
        max_length=50,
        choices=[
            ("request", "Request"),
            ("email_sent", "Email Sent"),
            ("link_opened", "Link Opened"),
            ("completed", "Completed"),
        ],
    )
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    timestamp = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.email or self.user} - {self.event} @ {self.timestamp}"

    
