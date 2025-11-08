from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from products.models import Firm, ProductType, ProductSubtype, Shop, ShopProductType, ShopProductSubtype, Product
from accounts.models import UserProfile


class Command(BaseCommand):
    help = 'Заполнить новую БД согласно примерам из ТЗ четвертого этапа'

    def handle(self, *args, **options):
        # Очищаем все данные
        Product.objects.all().delete()
        ShopProductSubtype.objects.all().delete()
        ShopProductType.objects.all().delete()
        Shop.objects.all().delete()
        ProductSubtype.objects.all().delete()
        ProductType.objects.all().delete()
        Firm.objects.all().delete()
        UserProfile.objects.all().delete()
        User.objects.all().delete()
        
        # 1. Таблица "producttype"
        pt1 = ProductType.objects.create(type_id=1, name='электроника')
        pt2 = ProductType.objects.create(type_id=2, name='одежда')
        pt3 = ProductType.objects.create(type_id=3, name='продукты')
        self.stdout.write('ProductType created')

        # 2. Таблица "productsubtype"
        # Электроника (type_id=1)
        ps1 = ProductSubtype.objects.create(subtype_id=1, name='компьютеры', product_type_id=1)
        ps2 = ProductSubtype.objects.create(subtype_id=2, name='телефоны', product_type_id=1)
        ps3 = ProductSubtype.objects.create(subtype_id=3, name='часы', product_type_id=1)
        ps4 = ProductSubtype.objects.create(subtype_id=4, name='фотоаппараты', product_type_id=1)
        ps5 = ProductSubtype.objects.create(subtype_id=5, name='телевизоры', product_type_id=1)
        ps6 = ProductSubtype.objects.create(subtype_id=6, name='бытовая техника', product_type_id=1)
        # Одежда (type_id=2)
        ps7 = ProductSubtype.objects.create(subtype_id=7, name='куртки', product_type_id=2)
        ps8 = ProductSubtype.objects.create(subtype_id=8, name='шубы', product_type_id=2)
        ps9 = ProductSubtype.objects.create(subtype_id=9, name='пальто', product_type_id=2)
        ps10 = ProductSubtype.objects.create(subtype_id=10, name='обувь', product_type_id=2)
        ps11 = ProductSubtype.objects.create(subtype_id=11, name='платья', product_type_id=2)
        # Продукты (type_id=3)
        ps12 = ProductSubtype.objects.create(subtype_id=12, name='мясные продукты', product_type_id=3)
        ps13 = ProductSubtype.objects.create(subtype_id=13, name='рыбные продукты', product_type_id=3)
        ps14 = ProductSubtype.objects.create(subtype_id=14, name='молочные продукты', product_type_id=3)
        ps15 = ProductSubtype.objects.create(subtype_id=15, name='консервы', product_type_id=3)
        ps16 = ProductSubtype.objects.create(subtype_id=16, name='крупы', product_type_id=3)
        ps17 = ProductSubtype.objects.create(subtype_id=17, name='конфеты', product_type_id=3)
        self.stdout.write('ProductSubtype created')

        # 3. Таблица "firm"
        firm1 = Firm.objects.create(name='Электро-Сити')
        firm2 = Firm.objects.create(name='ВкусМаркет')
        firm3 = Firm.objects.create(name='Восход')
        self.stdout.write('Firm created')

        # 4. Таблица "shop"
        shop1 = Shop.objects.create(name='ТехноМир', address='ул. Ленина, 15, Москва', firm=firm3)
        shop2 = Shop.objects.create(name='Модный Дом', address='пр. Мира, 25, Москва', firm=firm3)
        shop3 = Shop.objects.create(name='Продукты 24/7', address='ул. Пушкина, 10, Москва', firm=firm3)
        shop4 = Shop.objects.create(name='Универмаг Центр', address='пл. Революции, 5, Москва', firm=firm3)
        shop5 = Shop.objects.create(name='Э-Сити Центральный', address='ул. Горького, 10', firm=firm1)
        shop6 = Shop.objects.create(name='Э-Сити Восточный', address='пр. Технологический, 22', firm=firm1)
        shop7 = Shop.objects.create(name='ВкусМаркет Купчино', address='Купчинская, 5', firm=firm2)
        shop8 = Shop.objects.create(name='ВкусМаркет Центр', address='Молодежная, 3', firm=firm2)
        self.stdout.write('Shop created')

        # 5. Таблица "shop_product_types"
        ShopProductType.objects.create(shop=shop1, product_type_id=1)
        ShopProductType.objects.create(shop=shop4, product_type_id=2)
        ShopProductType.objects.create(shop=shop4, product_type_id=3)
        ShopProductType.objects.create(shop=shop5, product_type_id=1)
        ShopProductType.objects.create(shop=shop6, product_type_id=1)
        ShopProductType.objects.create(shop=shop2, product_type_id=2)
        ShopProductType.objects.create(shop=shop3, product_type_id=3)
        ShopProductType.objects.create(shop=shop7, product_type_id=2)
        ShopProductType.objects.create(shop=shop8, product_type_id=2)
        ShopProductType.objects.create(shop=shop4, product_type_id=1)
        self.stdout.write('ShopProductType created')

        # 6. Таблица "shop_product_subtypes" - создастся автоматически при добавлении товаров
        # Но для примера создадим несколько вручную
        ShopProductSubtype.objects.create(shop=shop1, subtype_id=1, type_id=1)
        ShopProductSubtype.objects.create(shop=shop1, subtype_id=2, type_id=1)
        ShopProductSubtype.objects.create(shop=shop1, subtype_id=3, type_id=1)
        ShopProductSubtype.objects.create(shop=shop4, subtype_id=7, type_id=2)
        ShopProductSubtype.objects.create(shop=shop4, subtype_id=10, type_id=2)
        ShopProductSubtype.objects.create(shop=shop4, subtype_id=11, type_id=2)
        ShopProductSubtype.objects.create(shop=shop4, subtype_id=12, type_id=3)
        ShopProductSubtype.objects.create(shop=shop4, subtype_id=14, type_id=3)
        ShopProductSubtype.objects.create(shop=shop4, subtype_id=17, type_id=3)
        ShopProductSubtype.objects.create(shop=shop5, subtype_id=2, type_id=1)
        ShopProductSubtype.objects.create(shop=shop6, subtype_id=2, type_id=1)
        self.stdout.write('ShopProductSubtype created')

        # 7. Таблица "product"
        Product.objects.create(
            name='iPhone 15 Pro', description='Новейший смартфон от Apple с титановым корпусом и камерой 48 МП',
            price=99999, product_subtype_id=2, product_type_id=1, product_shop_id=shop1
        )
        Product.objects.create(
            name='MacBook Air M2', description='Ультратонкий ноутбук с процессором Apple M2',
            price=129999, product_subtype_id=1, product_type_id=1, product_shop_id=shop1
        )
        Product.objects.create(
            name='Samsung Galaxy Watch 6', description='Умные часы с мониторингом здоровья и GPS',
            price=29999, product_subtype_id=3, product_type_id=1, product_shop_id=shop1
        )
        Product.objects.create(
            name='Кожаная куртка', description='Классическая кожаная куртка из натуральной кожи',
            price=15999, product_subtype_id=7, product_type_id=2, product_shop_id=shop4
        )
        Product.objects.create(
            name='Зимние сапоги', description='Теплые зимние сапоги с меховой подкладкой',
            price=8999, product_subtype_id=10, product_type_id=2, product_shop_id=shop4
        )
        Product.objects.create(
            name='Вечернее платье', description='Элегантное вечернее платье для особых случаев',
            price=12999, product_subtype_id=11, product_type_id=2, product_shop_id=shop4
        )
        Product.objects.create(
            name='Колбаса Докторская', description='Классическая докторская колбаса высшего сорта',
            price=450, product_subtype_id=12, product_type_id=3, product_shop_id=shop4
        )
        Product.objects.create(
            name='Молоко 3.2%', description='Свежее коровье молоко жирностью 3.2%',
            price=89, product_subtype_id=14, product_type_id=3, product_shop_id=shop4
        )
        Product.objects.create(
            name='Шоколадные конфеты', description='Ассорти шоколадных конфет в подарочной упаковке',
            price=599, product_subtype_id=17, product_type_id=3, product_shop_id=shop4
        )
        Product.objects.create(
            name='iPhone 13', description='iPhone 13 экс-год',
            price=79999, product_subtype_id=2, product_type_id=1, product_shop_id=shop5
        )
        Product.objects.create(
            name='iPhone 13', description='iPhone 13 Восточный',
            price=79999, product_subtype_id=2, product_type_id=1, product_shop_id=shop6
        )
        Product.objects.create(
            name='Samsung Galaxy S21', description='Galaxy S21',
            price=49999, product_subtype_id=2, product_type_id=1, product_shop_id=shop5
        )
        self.stdout.write('Product created')

        # 8. Обновить accounts_userprofile для менеджера (id=5)
        # Сначала создадим/обновим пользователей
        admin_user = User.objects.create_user(username='admin', email='admin@test.com', password='admin123', is_staff=True, is_superuser=True)
        manager_user = User.objects.create_user(username='manager', email='manager@test.com', password='manager123', is_staff=True)
        user1 = User.objects.create_user(username='user1', email='user1@test.com', password='user123')
        user2 = User.objects.create_user(username='user2', email='user2@test.com', password='user123')
        manager_ecity = User.objects.create_user(username='manager_ecity', email='m1@ecity.com', password='manager123')
        manager_vmarket = User.objects.create_user(username='manager_vmarket', email='m2@vmarket.com', password='manager123')
        
        UserProfile.objects.create(user=admin_user, role='admin')
        UserProfile.objects.create(user=manager_user, role='sales_executive', firm=firm3)  # id=5, firm_id=3
        UserProfile.objects.create(user=user1, role='user')
        UserProfile.objects.create(user=user2, role='user')
        UserProfile.objects.create(user=manager_ecity, role='sales_executive', firm=firm1)
        UserProfile.objects.create(user=manager_vmarket, role='sales_executive', firm=firm2)
        self.stdout.write('UserProfile created')

        self.stdout.write(self.style.SUCCESS('New database successfully populated according to requirements!'))

