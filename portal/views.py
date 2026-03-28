import random
import stripe
from django.conf import settings
from django.urls import reverse
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse, HttpResponse, HttpResponseForbidden
from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth import update_session_auth_hash
from django.core.mail import send_mail
from .models import CatalogItem, Order, OrderItem, UserProfile
from .utils import admin_or_403, get_safe_next_url
from django.contrib.auth import get_user_model

stripe.api_key = settings.STRIPE_SECRET_KEY


def index(request):
    return HttpResponse("Hello from portal!")

# =========================
# RBAC Controls Functions
# =========================

def get_user_category_queryset(request):
    user = request.user

    if user.groups.filter(name="PenetrationManager").exists():
        return CatalogItem.objects.filter(category="penetration")

    if user.groups.filter(name="ForensicsManager").exists():
        return CatalogItem.objects.filter(category="forensics")

    if user.groups.filter(name="TrainingManager").exists():
        return CatalogItem.objects.filter(category="training")

    # Default: no access
    return CatalogItem.objects.none()


def is_manager(user):
    return user.is_authenticated and user.groups.filter(
        name__in=["PenetrationManager", "ForensicsManager", "TrainingManager"]
    ).exists()

# =========================
# 2FA HELPERS
# =========================

def _generate_2fa_code():
    return f"{random.randint(0, 999999):06d}"


def _require_2fa(request):
    """
    Enforce 2FA ONLY for authenticated users.
    Anonymous users should be redirected to login, not 2FA.
    """
    # Only enforce 2FA if the user is logged in
    if request.user.is_authenticated:
        if not request.session.get("2fa_verified", False):
            next_url = request.get_full_path()
            return redirect(f"{reverse('two_factor_challenge')}?next={next_url}")

    return None



@login_required
def two_factor_challenge(request):
    """
    Step 2 of login: user must enter a one-time code sent via email.
    Code is stored in the session, not the database.
    """
    user = request.user

    # Use centralized safe redirect helper
    next_url = get_safe_next_url(request, default=reverse("dashboard"))

    if request.method == "GET":
        # Generate and send a new code
        code = _generate_2fa_code()
        request.session["2fa_code"] = code
        request.session["2fa_verified"] = False

        if user.email:
            send_mail(
                subject="Your CyberSecure 2FA Code",
                message=f"Your one-time security code is: {code}",
                from_email=getattr(settings, "DEFAULT_FROM_EMAIL", None),
                recipient_list=[user.email],
                fail_silently=True,
            )
        else:
            messages.warning(
                request,
                "No email is associated with your account. Contact an administrator."
            )

        return render(request, "portal/two_factor_challenge.html", {
            "next": next_url,
        })

    # POST: verify code
    entered_code = request.POST.get("code", "").strip()
    session_code = request.session.get("2fa_code")

    if not session_code:
        messages.error(request, "Your 2FA session has expired. A new code has been sent.")
        return redirect(f"{reverse('two_factor_challenge')}?next={next_url}")

    if entered_code != session_code:
        messages.error(request, "Invalid code. Please try again.")
        return render(request, "portal/two_factor_challenge.html", {
            "next": next_url,
        })

    # Success
    request.session["2fa_verified"] = True
    request.session.pop("2fa_code", None)
    messages.success(request, "Two-factor authentication successful.")

    return redirect(next_url)


# =========================
# DASHBOARD
# =========================
@login_required
def dashboard(request):
    twofa = _require_2fa(request)
    if twofa:
        return twofa

    is_admin = request.user.groups.filter(name='Admin').exists()
    role = request.user.profile.role

    if role == "penetration_manager":
        return render(request, "portal/manager/manager_penetration_dashboard.html", {"is_admin": is_admin})

    if role == "forensics_manager":
        return render(request, "portal/manager/manager_forensics_dashboard.html", {"is_admin": is_admin})

    if role == "training_manager":
        return render(request, "portal/manager/manager_training_dashboard.html", {"is_admin": is_admin})

    return render(request, "portal/dashboard.html", {"is_admin": is_admin})

# =========================
# CATALOG (USER VIEW)
# =========================
@login_required
def catalog(request):
    twofa = _require_2fa(request)
    if twofa:
        return twofa

    is_admin = request.user.groups.filter(name='Admin').exists()

    # Base queryset
    items = CatalogItem.objects.all()

    # Category filter
    category = request.GET.get("category")
    if category:
        items = items.filter(category=category)

    # Tier filter
    tier = request.GET.get("tier")
    if tier:
        items = items.filter(tier=tier)

    # Sorting
    sort = request.GET.get("sort")
    if sort == "name":
        items = items.order_by("name")
    elif sort == "price_asc":
        items = items.order_by("price")
    elif sort == "price_desc":
        items = items.order_by("-price")
    else:
        items = items.order_by("name")

    return render(request, "portal/catalog.html", {
        "items": items,
        "is_admin": is_admin,
        "category": category,
    })


@login_required
def service_detail(request, item_id):
    twofa = _require_2fa(request)
    if twofa:
        return twofa

    is_admin = request.user.groups.filter(name='Admin').exists()
    item = get_object_or_404(CatalogItem, id=item_id)

    related = CatalogItem.objects.filter(
        category=item.category
    ).exclude(id=item.id)[:3]

    return render(request, "portal/service_detail.html", {
        "item": item,
        "related": related,
        "is_admin": is_admin,
    })

# -----------------------------
# Catalog Landing Pages
# -----------------------------

def penetration_landing(request):
    return render(request, "portal/landing/penetration_landing.html")


def forensics_landing(request):
    return render(request, "portal/landing/forensics_landing.html")


def training_landing(request):
    return render(request, "portal/landing/training_landing.html")


# =========================
# ADMIN DASHBOARD
# =========================
@login_required
def admin_dashboard(request):
    check = admin_or_403(request)
    if check:
        return check

    twofa = _require_2fa(request)
    if twofa:
        return twofa

    return render(request, "portal/admin_dashboard.html", {"is_admin": True})


# =========================
# ADMIN CATALOG LIST
# =========================
@login_required
def admin_catalog_list(request):
    check = admin_or_403(request)
    if check:
        return check

    twofa = _require_2fa(request)
    if twofa:
        return twofa

    # Bulk delete
    if request.method == "POST":
        selected_ids = request.POST.getlist("selected_items")
        if selected_ids:
            CatalogItem.objects.filter(id__in=selected_ids).delete()
            messages.success(request, f"Deleted {len(selected_ids)} item(s).")
        return redirect("admin_catalog_list")

    # Search
    search_query = request.GET.get("search", "").strip()

    # Sorting
    sort = request.GET.get("sort", "name")
    direction = request.GET.get("dir", "asc")

    valid_sorts = {
        "name": "name",
        "price": "price",
        "stock": "stock",
    }

    sort_field = valid_sorts.get(sort, "name")
    if direction == "desc":
        sort_field = "-" + sort_field

    items = CatalogItem.objects.all()

    if search_query:
        items = items.filter(
            Q(name__icontains=search_query) |
            Q(description__icontains=search_query)
        )

    items = items.order_by(sort_field)

    paginator = Paginator(items, 10)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(request, "portal/admin_catalog_list.html", {
        "page_obj": page_obj,
        "is_admin": True,
        "sort": sort,
        "direction": direction,
        "search_query": search_query,
    })


# =========================
# ADMIN CATALOG ADD
# =========================
@login_required
def admin_catalog_add(request):
    check = admin_or_403(request)
    if check:
        return check

    twofa = _require_2fa(request)
    if twofa:
        return twofa

    if request.method == "POST":
        name = request.POST.get("name", "").strip()
        description = request.POST.get("description", "").strip()
        price = request.POST.get("price")
        stock = request.POST.get("stock")

        if not name or not description:
            messages.error(request, "Name and description are required.")
            return redirect("admin_catalog_add")

        CatalogItem.objects.create(
            name=name,
            description=description,
            price=price,
            stock=stock,
        )

        messages.success(request, "Catalog item added successfully.")
        return redirect("admin_catalog_list")

    return render(request, "portal/admin_catalog_add.html", {"is_admin": True})


# =========================
# ADMIN CATALOG EDIT
# =========================
@login_required
def admin_catalog_edit(request, item_id):
    check = admin_or_403(request)
    if check:
        return check

    twofa = _require_2fa(request)
    if twofa:
        return twofa

    item = get_object_or_404(CatalogItem, id=item_id)

    if request.method == "POST":
        item.name = request.POST.get("name", "").strip()
        item.description = request.POST.get("description", "").strip()
        item.price = request.POST.get("price")
        item.stock = request.POST.get("stock")
        item.tier = request.POST.get("tier")
        item.save()

        messages.success(request, "Catalog item updated successfully.")
        return redirect("admin_catalog_list")

    return render(request, "portal/admin_catalog_edit.html", {
        "item": item,
        "is_admin": True,
    })


# =========================
# ADMIN CATALOG DELETE
# =========================
@login_required
def admin_catalog_delete(request, item_id):
    check = admin_or_403(request)
    if check:
        return check

    twofa = _require_2fa(request)
    if twofa:
        return twofa

    item = get_object_or_404(CatalogItem, id=item_id)
    item.delete()

    messages.success(request, "Service deleted successfully.")
    return redirect("admin_catalog_list")


# =========================
# MANAGER CATALOG (RBAC VIEWS)
# =========================

@login_required
@user_passes_test(is_manager)
def manager_catalog_list(request):
    twofa = _require_2fa(request)
    if twofa:
        return twofa

    queryset = get_user_category_queryset(request)

    search_query = request.GET.get("search", "").strip()
    sort = request.GET.get("sort", "name")
    direction = request.GET.get("dir", "asc")

    if search_query:
        queryset = queryset.filter(
            Q(name__icontains=search_query) |
            Q(description__icontains=search_query)
        )

    valid_sorts = {
        "name": "name",
        "price": "price",
        "stock": "stock",
        "tier": "tier",
    }
    sort_field = valid_sorts.get(sort, "name")
    if direction == "desc":
        sort_field = "-" + sort_field

    queryset = queryset.order_by(sort_field)

    paginator = Paginator(queryset, 10)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    breadcrumbs = [
        ("Manager", None),
        ("Catalog", None),
    ]

    return render(request, "portal/manager/catalog_list.html", {
        "page_obj": page_obj,
        "search_query": search_query,
        "sort": sort,
        "direction": direction,
        "breadcrumbs": breadcrumbs,
    })


@login_required
@user_passes_test(is_manager)
def manager_catalog_add(request):
    twofa = _require_2fa(request)
    if twofa:
        return twofa

    breadcrumbs = [
        ("Manager", None),
        ("Catalog", reverse("manager_catalog_list")),
        ("Add Service", None),
    ]

    if request.method == "POST":
        name = request.POST.get("name", "").strip()
        description = request.POST.get("description", "").strip()
        price = request.POST.get("price")
        stock = request.POST.get("stock")
        tier = request.POST.get("tier")

        if not name or not description:
            messages.error(request, "Name and description are required.")
            return redirect("manager_catalog_add")

        user = request.user
        if user.groups.filter(name="PenetrationManager").exists():
            category = "penetration"
        elif user.groups.filter(name="ForensicsManager").exists():
            category = "forensics"
        elif user.groups.filter(name="TrainingManager").exists():
            category = "training"
        else:
            return HttpResponseForbidden("You do not have permission to add items.")

        CatalogItem.objects.create(
            name=name,
            description=description,
            price=price,
            stock=stock,
            tier=tier,
            category=category,
        )

        messages.success(request, "Service added successfully to your section.")
        return redirect("manager_catalog_list")

    return render(request, "portal/manager/catalog_add.html", {
        "breadcrumbs": breadcrumbs,
    })


@login_required
@user_passes_test(is_manager)
def manager_catalog_edit(request, item_id):
    twofa = _require_2fa(request)
    if twofa:
        return twofa

    queryset = get_user_category_queryset(request)
    item = get_object_or_404(queryset, id=item_id)

    breadcrumbs = [
        ("Manager", None),
        ("Catalog", reverse("manager_catalog_list")),
        ("Edit Service", None),
    ]

    if request.method == "POST":
        item.name = request.POST.get("name", "").strip()
        item.description = request.POST.get("description", "").strip()
        item.price = request.POST.get("price")
        item.stock = request.POST.get("stock")
        item.tier = request.POST.get("tier")
        item.save()

        messages.success(request, "Service updated successfully.")
        return redirect("manager_catalog_list")

    return render(request, "portal/manager/catalog_edit.html", {
        "item": item,
        "breadcrumbs": breadcrumbs,
    })


# =========================
# CART + CHECKOUT + ORDERS
# =========================

CART_SESSION_KEY = "cart"


def get_cart(request):
    return request.session.get(CART_SESSION_KEY, {})


def save_cart(request, cart):
    request.session[CART_SESSION_KEY] = cart
    request.session.modified = True


@login_required
def add_to_cart(request, item_id):
    twofa = _require_2fa(request)
    if twofa:
        return twofa

    if request.method != "POST":
        return HttpResponseForbidden("Invalid method for adding to cart.")

    item = get_object_or_404(CatalogItem, id=item_id)
    cart = get_cart(request)
    current_qty = cart.get(str(item_id), 0)
    if current_qty < 0:
        current_qty = 0
    cart[str(item_id)] = current_qty + 1
    save_cart(request, cart)
    messages.success(request, f"Added {item.name} to cart.")
    return redirect("catalog")


@login_required
def view_cart(request):
    twofa = _require_2fa(request)
    if twofa:
        return twofa

    cart = get_cart(request)
    item_ids = cart.keys()
    items = CatalogItem.objects.filter(id__in=item_ids)

    cart_items = []
    total = 0
    for item in items:
        qty = max(cart.get(str(item.id), 0), 0)
        subtotal = item.price * qty
        total += subtotal
        cart_items.append({
            "item": item,
            "quantity": qty,
            "subtotal": subtotal,
        })

    return render(request, "portal/cart.html", {
        "cart_items": cart_items,
        "total": total,
    })


@login_required
def remove_from_cart(request, item_id):
    twofa = _require_2fa(request)
    if twofa:
        return twofa

    if request.method != "POST":
        return HttpResponseForbidden("Invalid method for removing from cart.")

    cart = get_cart(request)
    if str(item_id) in cart:
        del cart[str(item_id)]
        save_cart(request, cart)
        messages.success(request, "Item removed from cart.")
    return redirect("view_cart")


@login_required
def checkout(request):
    twofa = _require_2fa(request)
    if twofa:
        return twofa

    cart = get_cart(request)
    if not cart:
        messages.warning(request, "Your cart is empty.")
        return redirect("catalog")

    item_ids = cart.keys()
    items = CatalogItem.objects.filter(id__in=item_ids)

    cart_items = []
    total = 0
    for item in items:
        qty = max(cart.get(str(item.id), 0), 0)
        subtotal = item.price * qty
        total += subtotal
        cart_items.append({
            "item": item,
            "quantity": qty,
            "subtotal": subtotal,
        })

    if request.method == "POST":
        order = Order.objects.create(
            user=request.user,
            status="pending",
            total_price=0,
        )
        for entry in cart_items:
            OrderItem.objects.create(
                order=order,
                catalog_item=entry["item"],
                quantity=entry["quantity"],
                price=entry["item"].price,
            )
        order.recalculate_total()
        save_cart(request, {})
        messages.success(request, f"Order #{order.id} created successfully.")
        return redirect("order_detail", order_id=order.id)

    return render(request, "portal/checkout.html", {
        "cart_items": cart_items,
        "total": total,
    })


# =========================
# STRIPE CHECKOUT FLOW
# =========================
@login_required
def create_checkout_session(request, order_id):
    twofa = _require_2fa(request)
    if twofa:
        return twofa

    order = get_object_or_404(Order, id=order_id, user=request.user)

    line_items = []
    for item in order.items.all():
        line_items.append({
            "price_data": {
                "currency": "usd",
                "product_data": {
                    "name": item.catalog_item.name,
                },
                "unit_amount": int(item.price * 100),
            },
            "quantity": item.quantity,
        })

    success_url = request.build_absolute_uri(
        reverse("payment_success", args=[order.id])
    )
    cancel_url = request.build_absolute_uri(
        reverse("payment_cancel", args=[order.id])
    )

    checkout_session = stripe.checkout.Session.create(
        payment_method_types=["card"],
        mode="payment",
        line_items=line_items,
        success_url=success_url,
        cancel_url=cancel_url,
        metadata={"order_id": str(order.id)},
    )

    return redirect(checkout_session.url)


@login_required
def payment_success(request, order_id):
    twofa = _require_2fa(request)
    if twofa:
        return twofa

    order = get_object_or_404(Order, id=order_id, user=request.user)
    if order.status == "pending":
        order.status = "paid"
        order.save()
    messages.success(request, f"Payment successful for Order #{order.id}.")
    return render(request, "portal/payment_success.html", {"order": order})


@login_required
def payment_cancel(request, order_id):
    twofa = _require_2fa(request)
    if twofa:
        return twofa

    order = get_object_or_404(Order, id=order_id, user=request.user)
    messages.warning(request, f"Payment was cancelled for Order #{order.id}.")
    return render(request, "portal/payment_cancel.html", {"order": order})


@csrf_exempt
def stripe_webhook(request):
    payload = request.body
    sig_header = request.META.get("HTTP_STRIPE_SIGNATURE", "")
    endpoint_secret = settings.STRIPE_WEBHOOK_SECRET

    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, endpoint_secret
        )
    except ValueError:
        return HttpResponse(status=400)
    except stripe.error.SignatureVerificationError:
        return HttpResponse(status=400)

    if event["type"] == "checkout.session.completed":
        session = event["data"]["object"]
        order_id = session.get("metadata", {}).get("order_id")
        if order_id:
            try:
                order = Order.objects.get(id=order_id)
                if order.status == "pending":
                    order.status = "paid"
                    order.save()
            except Order.DoesNotExist:
                pass

    return HttpResponse(status=200)


# =========================
# USER ORDERS
# =========================
@login_required
def my_orders(request):
    twofa = _require_2fa(request)
    if twofa:
        return twofa

    orders = Order.objects.filter(user=request.user).order_by("-created_at")
    paginator = Paginator(orders, 10)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)
    return render(request, "portal/my_orders.html", {
        "page_obj": page_obj,
    })


@login_required
def order_detail(request, order_id):
    twofa = _require_2fa(request)
    if twofa:
        return twofa

    order = get_object_or_404(Order, id=order_id)

    # Admins can view all orders
    if request.user.groups.filter(name="Admin").exists():
        return render(request, "portal/order_detail.html", {"order": order})

    # Users can only view their own orders
    if order.user != request.user:
        return HttpResponseForbidden("You do not have permission to view this order.")

    return render(request, "portal/order_detail.html", {"order": order})


# =========================
# ADMIN ORDER MANAGEMENT
# =========================
@login_required
def admin_order_list(request):
    check = admin_or_403(request)
    if check:
        return check

    twofa = _require_2fa(request)
    if twofa:
        return twofa

    search_query = request.GET.get("search", "").strip()
    status_filter = request.GET.get("status", "")

    orders = Order.objects.all().select_related("user").order_by("-created_at")

    if search_query:
        orders = orders.filter(
            Q(id__icontains=search_query) |
            Q(user__username__icontains=search_query) |
            Q(user__email__icontains=search_query)
        )

    if status_filter:
        orders = orders.filter(status=status_filter)

    paginator = Paginator(orders, 10)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(request, "portal/admin_order_list.html", {
        "page_obj": page_obj,
        "search_query": search_query,
        "status_filter": status_filter,
        "is_admin": True,
    })


@login_required
def admin_order_detail(request, order_id):
    check = admin_or_403(request)
    if check:
        return check

    twofa = _require_2fa(request)
    if twofa:
        return twofa

    order = get_object_or_404(Order, id=order_id)
    return render(request, "portal/admin_order_detail.html", {
        "order": order,
        "is_admin": True,
    })


@login_required
def admin_update_order_status(request, order_id):
    check = admin_or_403(request)
    if check:
        return check

    twofa = _require_2fa(request)
    if twofa:
        return twofa

    order = get_object_or_404(Order, id=order_id)

    if request.method == "POST":
        new_status = request.POST.get("status")
        if new_status in dict(Order.STATUS_CHOICES):
            order.status = new_status
            order.save()
            messages.success(
                request,
                f"Order #{order.id} status updated to {order.get_status_display()}."
            )
        else:
            messages.error(request, "Invalid status.")
        return redirect("admin_order_detail", order_id=order.id)

    return redirect("admin_order_detail", order_id=order.id)


# =========================
# USER PROFILE MANAGEMENT
# =========================
@login_required
def profile(request):
    twofa = _require_2fa(request)
    if twofa:
        return twofa

    is_admin = request.user.groups.filter(name='Admin').exists()
    profile_obj, created = UserProfile.objects.get_or_create(user=request.user)

    return render(request, "portal/profile.html", {
        "is_admin": is_admin,
        "profile": profile_obj,
    })


@login_required
def edit_profile(request):
    twofa = _require_2fa(request)
    if twofa:
        return twofa

    profile_obj, created = UserProfile.objects.get_or_create(user=request.user)

    if profile_obj.user != request.user:
        return HttpResponseForbidden("You cannot edit another user's profile.")

    if request.method == "POST":
        request.user.first_name = request.POST.get("first_name", "").strip()
        request.user.last_name = request.POST.get("last_name", "").strip()
        request.user.email = request.POST.get("email", "").strip()
        request.user.save()

        profile_obj.phone = request.POST.get("phone", "").strip()
        profile_obj.address = request.POST.get("address", "").strip()
        profile_obj.city = request.POST.get("city", "").strip()
        profile_obj.state = request.POST.get("state", "").strip()
        profile_obj.zipcode = request.POST.get("zipcode", "").strip()
        profile_obj.save()

        messages.success(request, "Profile updated successfully.")
        return redirect(get_safe_next_url(request, default=reverse("profile")))

    return render(request, "portal/profile_edit.html", {
        "profile": profile_obj,
        "is_admin": request.user.groups.filter(name='Admin').exists(),
    })


@login_required
def change_password(request):
    twofa = _require_2fa(request)
    if twofa:
        return twofa

    is_admin = request.user.groups.filter(name='Admin').exists()

    if request.method == "POST":
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            messages.success(request, "Password changed successfully.")
            return redirect("profile")
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = PasswordChangeForm(request.user)

    return render(request, "portal/change_password.html", {
        "form": form,
        "is_admin": is_admin,
    })

