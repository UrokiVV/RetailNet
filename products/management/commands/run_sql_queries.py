from django.core.management.base import BaseCommand
from django.db import connection


class Command(BaseCommand):
    help = 'Выполняет SQL запросы для поиска товаров'

    def handle(self, *args, **options):
        with connection.cursor() as cursor:
            # 1. Поиск товаров типа "электроника"
            self.stdout.write(self.style.SUCCESS('=== Search for electronics products ==='))
            cursor.execute("""
                SELECT 
                    p.name AS product_name,
                    p.description,
                    p.price,
                    pt.name AS product_type,
                    pst.name AS product_subtype,
                    s.name AS shop_name,
                    s.address AS shop_address
                FROM products_product p
                JOIN products_producttype pt ON p.product_type_id = pt.id
                JOIN products_productsubtype pst ON p.product_subtype_id = pst.id
                JOIN products_product_shop_addresses psa ON p.id = psa.product_id
                JOIN products_shop s ON psa.shop_id = s.id
                WHERE pt.name = 'электроника'
                ORDER BY p.name
            """)
            
            results = cursor.fetchall()
            for row in results:
                self.stdout.write(f"Product: {row[0]}, Price: {row[2]}, Type: {row[3]}, Subtype: {row[4]}, Shop: {row[5]} - {row[6]}")

            # 2. Поиск товаров подтипа "телефоны"
            self.stdout.write(self.style.SUCCESS('\n=== Search for phones ==='))
            cursor.execute("""
                SELECT 
                    p.name AS product_name,
                    p.description,
                    p.price,
                    pt.name AS product_type,
                    pst.name AS product_subtype,
                    s.name AS shop_name,
                    s.address AS shop_address
                FROM products_product p
                JOIN products_producttype pt ON p.product_type_id = pt.id
                JOIN products_productsubtype pst ON p.product_subtype_id = pst.id
                JOIN products_product_shop_addresses psa ON p.id = psa.product_id
                JOIN products_shop s ON psa.shop_id = s.id
                WHERE pst.name = 'телефоны'
                ORDER BY p.name
            """)
            
            results = cursor.fetchall()
            for row in results:
                self.stdout.write(f"Product: {row[0]}, Price: {row[2]}, Type: {row[3]}, Subtype: {row[4]}, Shop: {row[5]} - {row[6]}")

            # 3. Поиск товаров с "колбаса" в названии
            self.stdout.write(self.style.SUCCESS('\n=== Search for sausage products ==='))
            cursor.execute("""
                SELECT 
                    p.name AS product_name,
                    p.description,
                    p.price,
                    pt.name AS product_type,
                    pst.name AS product_subtype,
                    s.name AS shop_name,
                    s.address AS shop_address
                FROM products_product p
                JOIN products_producttype pt ON p.product_type_id = pt.id
                JOIN products_productsubtype pst ON p.product_subtype_id = pst.id
                JOIN products_product_shop_addresses psa ON p.id = psa.product_id
                JOIN products_shop s ON psa.shop_id = s.id
                WHERE p.name LIKE '%колбаса%'
                ORDER BY p.name
            """)
            
            results = cursor.fetchall()
            for row in results:
                self.stdout.write(f"Product: {row[0]}, Price: {row[2]}, Type: {row[3]}, Subtype: {row[4]}, Shop: {row[5]} - {row[6]}")

            # 4. Статистика по типам товаров
            self.stdout.write(self.style.SUCCESS('\n=== Product type statistics ==='))
            cursor.execute("""
                SELECT 
                    pt.name AS product_type,
                    COUNT(p.id) AS product_count,
                    AVG(p.price) AS average_price,
                    MIN(p.price) AS min_price,
                    MAX(p.price) AS max_price
                FROM products_product p
                JOIN products_producttype pt ON p.product_type_id = pt.id
                GROUP BY pt.id, pt.name
                ORDER BY product_count DESC
            """)
            
            results = cursor.fetchall()
            for row in results:
                self.stdout.write(f"Type: {row[0]}, Count: {row[1]}, Avg Price: {row[2]:.2f}, Min: {row[3]}, Max: {row[4]}")

        self.stdout.write(self.style.SUCCESS('\nSQL queries executed successfully!'))
