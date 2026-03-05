from .models import CatalogItem


def service_navigation(request):
    penetration_services = CatalogItem.objects.filter(category="penetration").order_by("price")
    forensic_services = CatalogItem.objects.filter(category="forensics").order_by("price")
    training_services = CatalogItem.objects.filter(category="training").order_by("price")

    return {
        "nav_penetration_services": penetration_services,
        "nav_forensic_services": forensic_services,
        "nav_training_services": training_services,
    }
