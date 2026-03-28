from django.urls import path
from . import views
from . import views_security_dashboard  

urlpatterns = [
    path("", views.home, name="home"),
    path("dashboard/", views.dashboard, name="dashboard"),

    # 2FA
    path("2fa/", views.two_factor_challenge, name="two_factor_challenge"),

    # Catalog + service detail
    path("catalog/", views.catalog, name="catalog"),
    path("catalog/service/<int:item_id>/", views.service_detail, name="service_detail"),

    # NEW: Category landing pages
    path("catalog/penetration/", views.penetration_landing, name="penetration_landing"),
    path("catalog/forensics/", views.forensics_landing, name="forensics_landing"),
    path("catalog/training/", views.training_landing, name="training_landing"),

    # Cart + checkout
    path("cart/add/<int:item_id>/", views.add_to_cart, name="add_to_cart"),
    path("cart/", views.view_cart, name="view_cart"),
    path("cart/remove/<int:item_id>/", views.remove_from_cart, name="remove_from_cart"),
    path("checkout/", views.checkout, name="checkout"),

    # Customer orders
    path("orders/", views.my_orders, name="my_orders"),
    path("orders/<int:order_id>/", views.order_detail, name="order_detail"),

    # Admin Dashboard
    path("admin-dashboard/", views.admin_dashboard, name="admin_dashboard"),

    # Admin Catalog Management
    path("admin/catalog/", views.admin_catalog_list, name="admin_catalog_list"),
    path("admin/catalog/add/", views.admin_catalog_add, name="admin_catalog_add"),
    path("admin/catalog/<int:item_id>/edit/", views.admin_catalog_edit, name="admin_catalog_edit"),
    path("admin/catalog/<int:item_id>/delete/", views.admin_catalog_delete, name="admin_catalog_delete"),

    # Admin orders
    path("admin-orders/", views.admin_order_list, name="admin_order_list"),
    path("admin-orders/<int:order_id>/", views.admin_order_detail, name="admin_order_detail"),
    path("admin-orders/<int:order_id>/update-status/", views.admin_update_order_status, name="admin_update_order_status"),

    # User Profile Management
    path("profile/", views.profile, name="profile"),
    path("profile/edit/", views.edit_profile, name="edit_profile"),
    path("profile/change-password/", views.change_password, name="change_password"),

    # Stripe Checkout Flow
    path("create-checkout-session/<int:order_id>/", views.create_checkout_session, name="create_checkout_session"),
    path("payment/success/<int:order_id>/", views.payment_success, name="payment_success"),
    path("payment/cancel/<int:order_id>/", views.payment_cancel, name="payment_cancel"),

    # Security Dashboard
    path(
        "security-dashboard/",
        views_security_dashboard.security_dashboard,
        name="security_dashboard",
    ),

    # RBAC Manager Views
    path("manager/catalog/", views.manager_catalog_list, name="manager_catalog_list"),
    path("manager/catalog/add/", views.manager_catalog_add, name="manager_catalog_add"),
    path("manager/catalog/<int:item_id>/edit/", views.manager_catalog_edit, name="manager_catalog_edit"),
]

