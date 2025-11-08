from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from products.models import ProductType, ProductSubtype, Shop, Product
from accounts.models import UserProfile


class Command(BaseCommand):
    help = 'Clear and recreate test data'

    def handle(self, *args, **options):
        # Очищаем все данные
        Product.objects.all().delete()
        ProductSubtype.objects.all().delete()
        ProductType.objects.all().delete()
        Shop.objects.all().delete()
        UserProfile.objects.all().delete()
        User.objects.filter(username__in=['admin', 'manager', 'user']).delete()
        
        self.stdout.write(self.style.SUCCESS('Old data cleared!'))
        
        # Создаем типы товаров
        electronics_type = ProductType.objects.create(
            type_id=1,
            name='электроника'
        )
        
        clothing_type = ProductType.objects.create(
            type_id=2,
            name='одежда'
        )
        
        food_type = ProductType.objects.create(
            type_id=3,
            name='продукты'
        )

        # Создаем подтипы товаров
        # Электроника
        computers_subtype = ProductSubtype.objects.create(
            subtype_id=1,
            name='компьютеры',
            product_type=electronics_type
        )
        
        phones_subtype = ProductSubtype.objects.create(
            subtype_id=2,
            name='телефоны',
            product_type=electronics_type
        )
        
        watches_subtype = ProductSubtype.objects.create(
            subtype_id=3,
            name='часы',
            product_type=electronics_type
        )
        
        cameras_subtype = ProductSubtype.objects.create(
            subtype_id=4,
            name='фотоаппараты',
            product_type=electronics_type
        )
        
        tvs_subtype = ProductSubtype.objects.create(
            subtype_id=5,
            name='телевизоры',
            product_type=electronics_type
        )
        
        appliances_subtype = ProductSubtype.objects.create(
            subtype_id=6,
            name='бытовая техника',
            product_type=electronics_type
        )

        # Одежда
        jackets_subtype = ProductSubtype.objects.create(
            subtype_id=7,
            name='куртки',
            product_type=clothing_type
        )
        
        coats_subtype = ProductSubtype.objects.create(
            subtype_id=8,
            name='шубы',
            product_type=clothing_type
        )
        
        overcoats_subtype = ProductSubtype.objects.create(
            subtype_id=9,
            name='пальто',
            product_type=clothing_type
        )
        
        shoes_subtype = ProductSubtype.objects.create(
            subtype_id=10,
            name='обувь',
            product_type=clothing_type
        )
        
        dresses_subtype = ProductSubtype.objects.create(
            subtype_id=11,
            name='платья',
            product_type=clothing_type
        )

        # Продукты
        meat_subtype = ProductSubtype.objects.create(
            subtype_id=12,
            name='мясные продукты',
            product_type=food_type
        )
        
        fish_subtype = ProductSubtype.objects.create(
            subtype_id=13,
            name='рыбные продукты',
            product_type=food_type
        )
        
        dairy_subtype = ProductSubtype.objects.create(
            subtype_id=14,
            name='молочные продукты',
            product_type=food_type
        )
        
        canned_subtype = ProductSubtype.objects.create(
            subtype_id=15,
            name='консервы',
            product_type=food_type
        )
        
        cereals_subtype = ProductSubtype.objects.create(
            subtype_id=16,
            name='крупы',
            product_type=food_type
        )
        
        sweets_subtype = ProductSubtype.objects.create(
            subtype_id=17,
            name='конфеты',
            product_type=food_type
        )

        # Создаем магазины
        electronics_shop = Shop.objects.create(
            name='ТехноМир',
            address='ул. Ленина, 15, Москва'
        )
        electronics_shop.product_types.add(electronics_type)

        clothing_shop = Shop.objects.create(
            name='Модный Дом',
            address='пр. Мира, 25, Москва'
        )
        clothing_shop.product_types.add(clothing_type)

        food_shop = Shop.objects.create(
            name='Продукты 24/7',
            address='ул. Пушкина, 10, Москва'
        )
        food_shop.product_types.add(food_type)

        universal_shop = Shop.objects.create(
            name='Универмаг Центр',
            address='пл. Революции, 5, Москва'
        )
        universal_shop.product_types.add(electronics_type, clothing_type, food_type)

        # Создаем товары
        # Электроника
        Product.objects.create(
            name='iPhone 15 Pro',
            product_type=electronics_type,
            product_subtype=phones_subtype,
            description='Новейший смартфон от Apple с титановым корпусом и камерой 48 МП',
            price=99999.00
        ).shop_addresses.add(electronics_shop, universal_shop)

        Product.objects.create(
            name='MacBook Air M2',
            product_type=electronics_type,
            product_subtype=computers_subtype,
            description='Ультратонкий ноутбук с процессором Apple M2',
            price=129999.00
        ).shop_addresses.add(electronics_shop, universal_shop)

        Product.objects.create(
            name='Samsung Galaxy Watch 6',
            product_type=electronics_type,
            product_subtype=watches_subtype,
            description='Умные часы с мониторингом здоровья и GPS',
            price=29999.00
        ).shop_addresses.add(electronics_shop, universal_shop)

        # Одежда
        Product.objects.create(
            name='Кожаная куртка',
            product_type=clothing_type,
            product_subtype=jackets_subtype,
            description='Классическая кожаная куртка из натуральной кожи',
            price=15999.00
        ).shop_addresses.add(clothing_shop, universal_shop)

        Product.objects.create(
            name='Зимние сапоги',
            product_type=clothing_type,
            product_subtype=shoes_subtype,
            description='Теплые зимние сапоги с меховой подкладкой',
            price=8999.00
        ).shop_addresses.add(clothing_shop, universal_shop)

        Product.objects.create(
            name='Вечернее платье',
            product_type=clothing_type,
            product_subtype=dresses_subtype,
            description='Элегантное вечернее платье для особых случаев',
            price=12999.00
        ).shop_addresses.add(clothing_shop, universal_shop)

        # Продукты
        Product.objects.create(
            name='Колбаса Докторская',
            product_type=food_type,
            product_subtype=meat_subtype,
            description='Классическая докторская колбаса высшего сорта',
            price=450.00
        ).shop_addresses.add(food_shop, universal_shop)

        Product.objects.create(
            name='Молоко 3.2%',
            product_type=food_type,
            product_subtype=dairy_subtype,
            description='Свежее коровье молоко жирностью 3.2%',
            price=89.00
        ).shop_addresses.add(food_shop, universal_shop)

        Product.objects.create(
            name='Шоколадные конфеты',
            product_type=food_type,
            product_subtype=sweets_subtype,
            description='Ассорти шоколадных конфет в подарочной упаковке',
            price=599.00
        ).shop_addresses.add(food_shop, universal_shop)

        # Создаем пользователей с разными ролями
        admin_user = User.objects.create_user(
            username='admin',
            email='admin@retailnet.com',
            password='admin123',
            is_staff=True,
            is_superuser=True
        )
        UserProfile.objects.create(user=admin_user, role='admin')

        manager_user = User.objects.create_user(
            username='manager',
            email='manager@retailnet.com',
            password='manager123',
            is_staff=True
        )
        UserProfile.objects.create(user=manager_user, role='sales_executive')

        regular_user = User.objects.create_user(
            username='user',
            email='user@retailnet.com',
            password='user123'
        )
        UserProfile.objects.create(user=regular_user, role='user')

        self.stdout.write(self.style.SUCCESS('Test data recreated successfully!'))
