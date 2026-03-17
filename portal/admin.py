from django.contrib import admin
from .models import CatalogItem, UserProfile, Order, OrderItem
from .models import LoginAttempt, PasswordResetLog

@admin.register(CatalogItem)
class CatalogItemAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "tier", "price", "stock")
    list_filter = ("category", "tier")
    search_fields = ("name", "description")

admin.site.register(UserProfile)
admin.site.register(Order)
admin.site.register(OrderItem)


@admin.register(LoginAttempt)
class LoginAttemptAdmin(admin.ModelAdmin):
    list_display = ("username", "user", "ip_address", "timestamp", "success", "failure_reason")
    list_filter = ("success", "timestamp")
    search_fields = ("username", "user__username", "ip_address", "failure_reason")


@admin.register(PasswordResetLog)
class PasswordResetLogAdmin(admin.ModelAdmin):
    list_display = ("user", "email", "event", "ip_address", "timestamp")
    list_filter = ("event", "timestamp")
    search_fields = ("email", "user__username", "ip_address")
