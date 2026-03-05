from django.core.management.base import BaseCommand
from portal.models import CatalogItem


class Command(BaseCommand):
    help = "Load Penetration Services into CatalogItem"

    def handle(self, *args, **kwargs):
        if CatalogItem.objects.filter(category="penetration").exists():
            self.stdout.write(self.style.WARNING("Penetration Services already loaded."))
            return

        items = [
            {
                "name": "CrowdStrike Penetration Testing",
                "description": (
                    "Enterprise-grade penetration testing simulating advanced real-world "
                    "threat actors. Includes adversary emulation, detection validation, "
                    "and detailed remediation reporting tailored to large-scale environments."
                ),
                "price": 30000.00,
            },
            {
                "name": "Black Hills Information Security (BHIS)",
                "description": (
                    "Comprehensive penetration testing across enterprise environments. "
                    "Includes vulnerability discovery, exploitation validation, and "
                    "clear, actionable reporting for remediation."
                ),
                "price": 20000.00,
            },
            {
                "name": "TCM Security Penetration Testing",
                "description": (
                    "Practical penetration testing services focusing on realistic attack "
                    "scenarios. Covers external, internal, and application testing with "
                    "clear communication and prioritized findings."
                ),
                "price": 10000.00,
            },
            {
                "name": "TrustedSec Penetration Testing",
                "description": (
                    "TrustedSec simulates real-world security assessments to uncover vulnerabilities, "
                    "evaluate defense effectiveness, and provide actionable insights. Their services focus on realistic "
                    "attack transmissions, prioritized reporting, and enhancing overall security readiness."
                ),
                "price": 25000.00,
            },
        ]

        for item in items:
            CatalogItem.objects.create(
                name=item["name"],
                description=item["description"],
                price=item["price"],
                stock=999,  # generous stock for testing
                category="penetration",
            )

        self.stdout.write(self.style.SUCCESS("Penetration Services loaded successfully!"))
