from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from products.models import Firm, Shop, ProductType, ProductSubtype, Product
from accounts.models import UserProfile

class Command(BaseCommand):
    help = 'Добавить тестовые фирмы, магазины, менеджеров и товары.'

    def handle(self, *args, **options):
        # Фирмы
        ecity = Firm.objects.get_or_create(name='Электро-Сити')[0]
        vmarket = Firm.objects.get_or_create(name='ВкусМаркет')[0]

        # Типы и группы (общие для всех)
        electronics = ProductType.objects.get_or_create(type_id=10, name='электроника')[0]
        food = ProductType.objects.get_or_create(type_id=11, name='продукты')[0]
        phones = ProductSubtype.objects.get_or_create(subtype_id=21, name='телефоны', product_type=electronics)[0]
        candy = ProductSubtype.objects.get_or_create(subtype_id=22, name='конфеты', product_type=food)[0]
        milk = ProductSubtype.objects.get_or_create(subtype_id=23, name='молочные продукты', product_type=food)[0]

        # Магазины каждой фирмы
        ecity_shop1 = Shop.objects.get_or_create(name='Э-Сити Центральный', address='ул. Горького, 10', firm=ecity)[0]
        ecity_shop2 = Shop.objects.get_or_create(name='Э-Сити Восточный', address='пр. Технологический, 22', firm=ecity)[0]
        vmarket_shop1 = Shop.objects.get_or_create(name='ВкусМаркет Купчино', address='Купчинская, 5', firm=vmarket)[0]
        vmarket_shop2 = Shop.objects.get_or_create(name='ВкусМаркет Центр', address='Молодежная, 3', firm=vmarket)[0]
        # Типы к магазинам
        for shop in [ecity_shop1, ecity_shop2]: shop.product_types.add(electronics)
        for shop in [vmarket_shop1, vmarket_shop2]: shop.product_types.add(food)

        # Менеджеры
        m1_user = User.objects.create_user(username='manager_ecity', password='manager123', email='m1@ecity.com')
        m2_user = User.objects.create_user(username='manager_vmarket', password='manager123', email='m2@vmarket.com')
        up1 = UserProfile.objects.create(user=m1_user, role='sales_executive', firm=ecity)
        up2 = UserProfile.objects.create(user=m2_user, role='sales_executive', firm=vmarket)

        # Товары: телефоны (для электро-сити)
        iphone1 = Product.objects.create(
            name='iPhone 13', product_type=electronics, product_subtype=phones, price=79999, description='iPhone 13 экс-год', firm=ecity)
        iphone1.shop_addresses.add(ecity_shop1)
        iphone2 = Product.objects.create(
            name='iPhone 13', product_type=electronics, product_subtype=phones, price=82999, description='iPhone 13 Восточный', firm=ecity)
        iphone2.shop_addresses.add(ecity_shop2)
        samsung = Product.objects.create(
            name='Samsung Galaxy S21', product_type=electronics, product_subtype=phones, price=49999, description='Galaxy S21', firm=ecity)
        samsung.shop_addresses.add(ecity_shop1, ecity_shop2)
        # Товары: продукты (для Vkusmarket)
        candy1 = Product.objects.create(
            name='Мишки в лесу', product_type=food, product_subtype=candy, price=399, description='Желейные мишки в ассортименте', firm=vmarket)
        candy1.shop_addresses.add(vmarket_shop1)
        candy2 = Product.objects.create(
            name='Мишки в лесу', product_type=food, product_subtype=candy, price=349, description='Желейные мишки акция', firm=vmarket)
        candy2.shop_addresses.add(vmarket_shop2)
        milk1 = Product.objects.create(
            name='Молоко 1л', product_type=food, product_subtype=milk, price=69, description='Молоко пастеризованное', firm=vmarket)
        milk1.shop_addresses.add(vmarket_shop1, vmarket_shop2)

        self.stdout.write(self.style.SUCCESS('Тестовые фирмы, магазины, менеджеры и товары успешно созданы!'))
