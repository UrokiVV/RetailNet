from django.core.management.base import BaseCommand
from django.db import models
from products.models import Product, ProductType, ProductSubtype, Shop


class Command(BaseCommand):
    help = 'Check database data using Django ORM'

    def handle(self, *args, **options):
        # 1. Check electronics products
        self.stdout.write(self.style.SUCCESS('=== Electronics Products ==='))
        electronics_type = ProductType.objects.get(name='электроника')
        electronics_products = Product.objects.filter(product_type=electronics_type)
        
        for product in electronics_products:
            self.stdout.write(f"Product: {product.name}, Price: {product.price}")

        # 2. Check phone products
        self.stdout.write(self.style.SUCCESS('\n=== Phone Products ==='))
        phone_subtype = ProductSubtype.objects.get(name='телефоны')
        phone_products = Product.objects.filter(product_subtype=phone_subtype)
        
        for product in phone_products:
            self.stdout.write(f"Product: {product.name}, Price: {product.price}")

        # 3. Check sausage products
        self.stdout.write(self.style.SUCCESS('\n=== Sausage Products ==='))
        sausage_products = Product.objects.filter(name__icontains='колбаса')
        
        for product in sausage_products:
            self.stdout.write(f"Product: {product.name}, Price: {product.price}")

        # 4. Product statistics
        self.stdout.write(self.style.SUCCESS('\n=== Product Statistics ==='))
        for product_type in ProductType.objects.all():
            count = Product.objects.filter(product_type=product_type).count()
            avg_price = Product.objects.filter(product_type=product_type).aggregate(
                avg_price=models.Avg('price')
            )['avg_price'] or 0
            self.stdout.write(f"Type ID: {product_type.type_id}, Count: {count}, Avg Price: {avg_price:.2f}")

        self.stdout.write(self.style.SUCCESS('\nData check completed successfully!'))
