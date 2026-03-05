from django.contrib import admin
from .models import CatalogItem, UserProfile, Order, OrderItem

@admin.register(CatalogItem)
class CatalogItemAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "tier", "price", "stock")
    list_filter = ("category", "tier")
    search_fields = ("name", "description")

admin.site.register(UserProfile)
admin.site.register(Order)
admin.site.register(OrderItem)
