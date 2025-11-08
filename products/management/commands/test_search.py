from django.core.management.base import BaseCommand
from django.db.models import Q
from products.models import Product


class Command(BaseCommand):
    help = 'Test product search functionality'

    def handle(self, *args, **options):
        # Тестовые запросы
        test_queries = [
            'куртка',
            'Куртка', 
            'КУРТКА',
            'конфеты',
            'Конфеты',
            'КОНФЕТЫ',
            'колбаса',
            'Колбаса',
            'КОЛБАСА',
            'платье',
            'Платье',
            'ПЛАТЬЕ',
        ]
        
        for query in test_queries:
            self.stdout.write(f"\n=== Поиск: '{query}' ===")
            
            # Создаем несколько вариантов поискового запроса
            search_variants = [
                query,
                query.lower(),
                query.upper(),
                query.capitalize(),
            ]
            
            # Создаем Q объекты для каждого варианта
            search_q = Q()
            for variant in search_variants:
                search_q |= Q(name__icontains=variant) | Q(description__icontains=variant)
            
            products = Product.objects.filter(search_q).distinct()
            
            if products:
                for product in products:
                    self.stdout.write(f"  ✓ {product.name}")
            else:
                self.stdout.write(f"  ✗ Ничего не найдено")
        
        self.stdout.write(self.style.SUCCESS('\nТестирование поиска завершено!'))
