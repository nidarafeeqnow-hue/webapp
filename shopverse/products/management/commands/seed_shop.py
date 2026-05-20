from django.core.management.base import BaseCommand

from cart.models import Coupon
from products.models import Category, Product


class Command(BaseCommand):
    help = "Create sample categories, products, and coupons."

    def handle(self, *args, **options):
        catalog = {
            "Electronics": [
                ("Auralite Wireless Headphones", "SV-AUD-001", 6999, 25),
                ("Nova Smart Watch", "SV-WCH-001", 8999, 14),
                ("Volt Mini Speaker", "SV-SPK-001", 3499, 40),
            ],
            "Home": [
                ("Luma Desk Lamp", "SV-HOM-001", 2499, 18),
                ("Cloud Cotton Throw", "SV-HOM-002", 1899, 35),
                ("Ceramic Pour Over Kit", "SV-HOM-003", 2299, 20),
            ],
            "Lifestyle": [
                ("Transit Everyday Backpack", "SV-BAG-001", 4599, 12),
                ("Orbit Stainless Bottle", "SV-BTL-001", 1299, 50),
                ("Focus Notebook Set", "SV-NBK-001", 899, 60),
            ],
        }

        for category_name, products in catalog.items():
            category, _ = Category.objects.get_or_create(name=category_name)
            for name, sku, price, stock in products:
                Product.objects.update_or_create(
                    sku=sku,
                    defaults={
                        "category": category,
                        "name": name,
                        "description": (
                            "A carefully selected ShopVerse product with durable materials, "
                            "clean design, and dependable everyday performance."
                        ),
                        "price": price,
                        "compare_at_price": price + 800,
                        "stock": stock,
                        "featured": stock <= 25,
                        "active": True,
                    },
                )

        Coupon.objects.get_or_create(code="WELCOME10", defaults={"discount_percent": 10, "active": True})
        Coupon.objects.get_or_create(code="FESTIVE15", defaults={"discount_percent": 15, "active": True})
        self.stdout.write(self.style.SUCCESS("Sample ShopVerse data created."))
