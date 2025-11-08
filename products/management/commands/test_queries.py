from django.core.management.base import BaseCommand
from django.db import connection


class Command(BaseCommand):
    help = 'Test SQL queries for product search'

    def handle(self, *args, **options):
        with connection.cursor() as cursor:
            # 1. Search for electronics products
            self.stdout.write(self.style.SUCCESS('=== Electronics Products ==='))
            cursor.execute("""
                SELECT 
                    p.name AS product_name,
                    p.price,
                    pt.name AS product_type
                FROM products_product p
                JOIN products_producttype pt ON p.product_type_id = pt.id
                WHERE pt.name = 'электроника'
                ORDER BY p.name
            """)
            
            results = cursor.fetchall()
            for row in results:
                self.stdout.write(f"Product: {row[0]}, Price: {row[1]}, Type: {row[2]}")

            # 2. Search for phones
            self.stdout.write(self.style.SUCCESS('\n=== Phone Products ==='))
            cursor.execute("""
                SELECT 
                    p.name AS product_name,
                    p.price,
                    pst.name AS product_subtype
                FROM products_product p
                JOIN products_productsubtype pst ON p.product_subtype_id = pst.id
                WHERE pst.name = 'телефоны'
                ORDER BY p.name
            """)
            
            results = cursor.fetchall()
            for row in results:
                self.stdout.write(f"Product: {row[0]}, Price: {row[1]}, Subtype: {row[2]}")

            # 3. Search for sausage products
            self.stdout.write(self.style.SUCCESS('\n=== Sausage Products ==='))
            cursor.execute("""
                SELECT 
                    p.name AS product_name,
                    p.price,
                    pst.name AS product_subtype
                FROM products_product p
                JOIN products_productsubtype pst ON p.product_subtype_id = pst.id
                WHERE p.name LIKE '%колбаса%'
                ORDER BY p.name
            """)
            
            results = cursor.fetchall()
            for row in results:
                self.stdout.write(f"Product: {row[0]}, Price: {row[1]}, Subtype: {row[2]}")

            # 4. Product statistics
            self.stdout.write(self.style.SUCCESS('\n=== Product Statistics ==='))
            cursor.execute("""
                SELECT 
                    pt.name AS product_type,
                    COUNT(p.id) AS product_count,
                    AVG(p.price) AS average_price
                FROM products_product p
                JOIN products_producttype pt ON p.product_type_id = pt.id
                GROUP BY pt.id, pt.name
                ORDER BY product_count DESC
            """)
            
            results = cursor.fetchall()
            for row in results:
                self.stdout.write(f"Type: {row[0]}, Count: {row[1]}, Avg Price: {row[2]:.2f}")

        self.stdout.write(self.style.SUCCESS('\nQueries completed successfully!'))

