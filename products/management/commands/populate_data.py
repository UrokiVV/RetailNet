from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from products.models import ProductType, ProductSubtype, Shop, Product
from accounts.models import UserProfile


class Command(BaseCommand):
    help = 'Заполняет базу данных тестовыми данными'

    def handle(self, *args, **options):
        # Создаем типы товаров
        electronics_type = ProductType.objects.get_or_create(
            type_id=1,
            defaults={'name': 'электроника'}
        )[0]
        
        clothing_type = ProductType.objects.get_or_create(
            type_id=2,
            defaults={'name': 'одежда'}
        )[0]
        
        food_type = ProductType.objects.get_or_create(
            type_id=3,
            defaults={'name': 'продукты'}
        )[0]

        # Создаем подтипы товаров
        # Электроника
        computers_subtype = ProductSubtype.objects.get_or_create(
            subtype_id=1,
            defaults={'name': 'компьютеры', 'product_type': electronics_type}
        )[0]
        
        phones_subtype = ProductSubtype.objects.get_or_create(
            subtype_id=2,
            defaults={'name': 'телефоны', 'product_type': electronics_type}
        )[0]
        
        watches_subtype = ProductSubtype.objects.get_or_create(
            subtype_id=3,
            defaults={'name': 'часы', 'product_type': electronics_type}
        )[0]
        
        cameras_subtype = ProductSubtype.objects.get_or_create(
            subtype_id=4,
            defaults={'name': 'фотоаппараты', 'product_type': electronics_type}
        )[0]
        
        tvs_subtype = ProductSubtype.objects.get_or_create(
            subtype_id=5,
            defaults={'name': 'телевизоры', 'product_type': electronics_type}
        )[0]
        
        appliances_subtype = ProductSubtype.objects.get_or_create(
            subtype_id=6,
            defaults={'name': 'бытовая техника', 'product_type': electronics_type}
        )[0]

        # Одежда
        jackets_subtype = ProductSubtype.objects.get_or_create(
            subtype_id=7,
            defaults={'name': 'куртки', 'product_type': clothing_type}
        )[0]
        
        coats_subtype = ProductSubtype.objects.get_or_create(
            subtype_id=8,
            defaults={'name': 'шубы', 'product_type': clothing_type}
        )[0]
        
        overcoats_subtype = ProductSubtype.objects.get_or_create(
            subtype_id=9,
            defaults={'name': 'пальто', 'product_type': clothing_type}
        )[0]
        
        shoes_subtype = ProductSubtype.objects.get_or_create(
            subtype_id=10,
            defaults={'name': 'обувь', 'product_type': clothing_type}
        )[0]
        
        dresses_subtype = ProductSubtype.objects.get_or_create(
            subtype_id=11,
            defaults={'name': 'платья', 'product_type': clothing_type}
        )[0]

        # Продукты
        meat_subtype = ProductSubtype.objects.get_or_create(
            subtype_id=12,
            defaults={'name': 'мясные продукты', 'product_type': food_type}
        )[0]
        
        fish_subtype = ProductSubtype.objects.get_or_create(
            subtype_id=13,
            defaults={'name': 'рыбные продукты', 'product_type': food_type}
        )[0]
        
        dairy_subtype = ProductSubtype.objects.get_or_create(
            subtype_id=14,
            defaults={'name': 'молочные продукты', 'product_type': food_type}
        )[0]
        
        canned_subtype = ProductSubtype.objects.get_or_create(
            subtype_id=15,
            defaults={'name': 'консервы', 'product_type': food_type}
        )[0]
        
        cereals_subtype = ProductSubtype.objects.get_or_create(
            subtype_id=16,
            defaults={'name': 'крупы', 'product_type': food_type}
        )[0]
        
        sweets_subtype = ProductSubtype.objects.get_or_create(
            subtype_id=17,
            defaults={'name': 'конфеты', 'product_type': food_type}
        )[0]

        # Создаем магазины
        electronics_shop = Shop.objects.get_or_create(
            name='ТехноМир',
            defaults={'address': 'ул. Ленина, 15, Москва'}
        )[0]
        electronics_shop.product_types.add(electronics_type)

        clothing_shop = Shop.objects.get_or_create(
            name='Модный Дом',
            defaults={'address': 'пр. Мира, 25, Москва'}
        )[0]
        clothing_shop.product_types.add(clothing_type)

        food_shop = Shop.objects.get_or_create(
            name='Продукты 24/7',
            defaults={'address': 'ул. Пушкина, 10, Москва'}
        )[0]
        food_shop.product_types.add(food_type)

        universal_shop = Shop.objects.get_or_create(
            name='Универмаг Центр',
            defaults={'address': 'пл. Революции, 5, Москва'}
        )[0]
        universal_shop.product_types.add(electronics_type, clothing_type, food_type)

        # Создаем товары
        # Электроника
        Product.objects.get_or_create(
            name='iPhone 15 Pro',
            defaults={
                'product_type': electronics_type,
                'product_subtype': phones_subtype,
                'description': 'Новейший смартфон от Apple с титановым корпусом и камерой 48 МП',
                'price': 99999.00
            }
        )[0].shop_addresses.add(electronics_shop, universal_shop)

        Product.objects.get_or_create(
            name='MacBook Air M2',
            defaults={
                'product_type': electronics_type,
                'product_subtype': computers_subtype,
                'description': 'Ультратонкий ноутбук с процессором Apple M2',
                'price': 129999.00
            }
        )[0].shop_addresses.add(electronics_shop, universal_shop)

        Product.objects.get_or_create(
            name='Samsung Galaxy Watch 6',
            defaults={
                'product_type': electronics_type,
                'product_subtype': watches_subtype,
                'description': 'Умные часы с мониторингом здоровья и GPS',
                'price': 29999.00
            }
        )[0].shop_addresses.add(electronics_shop, universal_shop)

        # Одежда
        Product.objects.get_or_create(
            name='Кожаная куртка',
            defaults={
                'product_type': clothing_type,
                'product_subtype': jackets_subtype,
                'description': 'Классическая кожаная куртка из натуральной кожи',
                'price': 15999.00
            }
        )[0].shop_addresses.add(clothing_shop, universal_shop)

        Product.objects.get_or_create(
            name='Зимние сапоги',
            defaults={
                'product_type': clothing_type,
                'product_subtype': shoes_subtype,
                'description': 'Теплые зимние сапоги с меховой подкладкой',
                'price': 8999.00
            }
        )[0].shop_addresses.add(clothing_shop, universal_shop)

        Product.objects.get_or_create(
            name='Вечернее платье',
            defaults={
                'product_type': clothing_type,
                'product_subtype': dresses_subtype,
                'description': 'Элегантное вечернее платье для особых случаев',
                'price': 12999.00
            }
        )[0].shop_addresses.add(clothing_shop, universal_shop)

        # Продукты
        Product.objects.get_or_create(
            name='Колбаса Докторская',
            defaults={
                'product_type': food_type,
                'product_subtype': meat_subtype,
                'description': 'Классическая докторская колбаса высшего сорта',
                'price': 450.00
            }
        )[0].shop_addresses.add(food_shop, universal_shop)

        Product.objects.get_or_create(
            name='Молоко 3.2%',
            defaults={
                'product_type': food_type,
                'product_subtype': dairy_subtype,
                'description': 'Свежее коровье молоко жирностью 3.2%',
                'price': 89.00
            }
        )[0].shop_addresses.add(food_shop, universal_shop)

        Product.objects.get_or_create(
            name='Шоколадные конфеты',
            defaults={
                'product_type': food_type,
                'product_subtype': sweets_subtype,
                'description': 'Ассорти шоколадных конфет в подарочной упаковке',
                'price': 599.00
            }
        )[0].shop_addresses.add(food_shop, universal_shop)

        # Создаем пользователей с разными ролями
        admin_user = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@retailnet.com',
                'is_staff': True,
                'is_superuser': True
            }
        )[0]
        admin_user.set_password('admin123')
        admin_user.save()
        UserProfile.objects.get_or_create(
            user=admin_user,
            defaults={'role': 'admin'}
        )

        manager_user = User.objects.get_or_create(
            username='manager',
            defaults={
                'email': 'manager@retailnet.com',
                'is_staff': True
            }
        )[0]
        manager_user.set_password('manager123')
        manager_user.save()
        UserProfile.objects.get_or_create(
            user=manager_user,
            defaults={'role': 'sales_executive'}
        )

        regular_user = User.objects.get_or_create(
            username='user',
            defaults={
                'email': 'user@retailnet.com'
            }
        )[0]
        regular_user.set_password('user123')
        regular_user.save()
        UserProfile.objects.get_or_create(
            user=regular_user,
            defaults={'role': 'user'}
        )

        self.stdout.write(
            self.style.SUCCESS('Test data successfully created!')
        )
