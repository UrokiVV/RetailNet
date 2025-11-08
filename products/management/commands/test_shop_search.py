from django.core.management.base import BaseCommand
from django.db.models import Q
from products.models import Shop


class Command(BaseCommand):
    help = 'Test shop search functionality'

    def handle(self, *args, **options):
        # Тестовые запросы для магазинов
        test_queries = [
            'продукты',
            'Продукты',
            'ПРОДУКТЫ',
            'техно',
            'Техно',
            'ТЕХНО',
            'модный',
            'Модный',
            'МОДНЫЙ',
            'центр',
            'Центр',
            'ЦЕНТР',
        ]
        
        for query in test_queries:
            self.stdout.write(f"\n=== Поиск магазинов: '{query}' ===")
            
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
                search_q |= Q(name__icontains=variant) | Q(address__icontains=variant)
            
            shops = Shop.objects.filter(search_q)
            
            if shops:
                for shop in shops:
                    self.stdout.write(f"  ✓ {shop.name} - {shop.address}")
            else:
                self.stdout.write(f"  ✗ Ничего не найдено")
        
        self.stdout.write(self.style.SUCCESS('\nТестирование поиска магазинов завершено!'))
