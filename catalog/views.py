from django.shortcuts import render
from django.http import HttpResponse
from portal.models import CatalogItem

def index(request):
    category = request.GET.get("category", "")
    tier = request.GET.get("tier", "")
    sort = request.GET.get("sort", "")

    items = CatalogItem.objects.all()

    # Filter by category
    if category:
        items = items.filter(category=category)

    # Filter by tier
    if tier:
        items = items.filter(tier=tier)

    # Sorting
    if sort == "price_low":
        items = items.order_by("price")
    elif sort == "price_high":
        items = items.order_by("-price")

    context = {
        "items": items,
        "category": category,
        "tier": tier,
        "sort": sort,
    }

    return render(request, "portal/catalog.html", context)

