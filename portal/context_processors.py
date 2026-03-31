from .models import CatalogItem

def service_navigation(request):
    try:
        penetration_services = CatalogItem.objects.filter(category="penetration").order_by("price")
        forensic_services = CatalogItem.objects.filter(category="forensics").order_by("price")
        training_services = CatalogItem.objects.filter(category="training").order_by("price")
    except Exception:
        # If database isn't ready or model fails, return empty lists
        penetration_services = []
        forensic_services = []
        training_services = []

    return {
        "nav_penetration_services": penetration_services,
        "nav_forensic_services": forensic_services,
        "nav_training_services": training_services,
    }

