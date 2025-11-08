from django.core.management.base import BaseCommand
from products.models import ProductType, ProductSubtype


class Command(BaseCommand):
    help = 'Check product types and subtypes relationships'

    def handle(self, *args, **options):
        print("=== Product Types and Subtypes ===")
        
        for product_type in ProductType.objects.all():
            print(f"\n{product_type.name} (ID: {product_type.type_id}):")
            subtypes = ProductSubtype.objects.filter(product_type=product_type)
            for subtype in subtypes:
                print(f"  - {subtype.name} (ID: {subtype.subtype_id})")
        
        self.stdout.write(self.style.SUCCESS('Check completed!'))
