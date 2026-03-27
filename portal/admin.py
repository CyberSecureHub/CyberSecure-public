from django.contrib import admin
from .models import CatalogItem, UserProfile, Order, OrderItem
from .models import LoginAttempt, PasswordResetLog


# ============================================================
# CATALOG ADMIN
# ============================================================

@admin.register(CatalogItem)
class CatalogItemAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "tier", "price", "stock")
    list_filter = ("category", "tier")
    search_fields = ("name", "description")


# ============================================================
# USER PROFILE ADMIN (UPDATED WITH ROLE SUPPORT)
# ============================================================

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "role", "phone", "city", "state")
    list_filter = ("role", "state", "city")
    search_fields = ("user__username", "user__email", "phone", "city", "state")


# ============================================================
# ORDER ADMIN
# ============================================================

admin.site.register(Order)
admin.site.register(OrderItem)


# ============================================================
# LOGIN ATTEMPT ADMIN
# ============================================================

@admin.register(LoginAttempt)
class LoginAttemptAdmin(admin.ModelAdmin):
    list_display = ("username", "user", "ip_address", "timestamp", "success", "failure_reason")
    list_filter = ("success", "timestamp")
    search_fields = ("username", "user__username", "ip_address", "failure_reason")


# ============================================================
# PASSWORD RESET LOG ADMIN
# ============================================================

@admin.register(PasswordResetLog)
class PasswordResetLogAdmin(admin.ModelAdmin):
    list_display = ("user", "email", "event", "ip_address", "timestamp")
    list_filter = ("event", "timestamp")
    search_fields = ("email", "user__username", "ip_address")


