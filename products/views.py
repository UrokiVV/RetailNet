import csv
import os
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404, redirect
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import JsonResponse, HttpResponseForbidden, HttpResponse
from django.conf import settings
from .models import Product, ProductType, ProductSubtype, Shop, ShopProductType, ShopProductSubtype
from accounts.models import UserProfile
from .forms import ProductCreationForm, get_available_images
from django.contrib import messages


def parse_shop_numbers(shop_numbers_str, available_shops):
    """
    Парсит строку с номерами магазинов и возвращает список выбранных магазинов.
    
    Args:
        shop_numbers_str: Строка типа "1, 2, 3" или "все"
        available_shops: QuerySet или список доступных магазинов
        
    Returns:
        tuple: (список выбранных магазинов, ошибка если есть)
    """
    if not shop_numbers_str or not shop_numbers_str.strip():
        return None, "Введите номера магазинов."
    
    shop_numbers_str = shop_numbers_str.strip().lower()
    
    # Если "все" - возвращаем все магазины
    if shop_numbers_str == 'все' or shop_numbers_str == 'all':
        shops_list = list(available_shops)
        return shops_list, None
    
    # Парсим номера
    try:
        numbers = [int(n.strip()) for n in shop_numbers_str.split(',') if n.strip()]
    except ValueError:
        return None, "Некорректный формат номеров. Используйте формат: 1, 2, 3"
    
    if not numbers:
        return None, "Введите хотя бы один номер магазина."
    
    # Проверяем, что номера валидны (начинаются с 1)
    if min(numbers) < 1:
        return None, "Номера магазинов должны начинаться с 1."
    
    if max(numbers) > len(available_shops):
        return None, f"Максимальный номер магазина: {len(available_shops)}."
    
    # Получаем выбранные магазины (индексы начинаются с 0)
    selected_shops = []
    shops_list = list(available_shops)
    for num in numbers:
        if 1 <= num <= len(shops_list):
            selected_shops.append(shops_list[num - 1])
        else:
            return None, f"Магазин с номером {num} не найден."
    
    return selected_shops, None


def all_products(request):
    """Страница-8: Все товары"""
    products = Product.objects.all().order_by('product_type_id', 'price')
    
    # Общее количество товаров (до пагинации)
    total_products_count = products.count()
    
    # Пагинация
    paginator = Paginator(products, 9)  # 9 товаров на страницу
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'products': page_obj,
        'total_products_count': total_products_count,
    }
    return render(request, 'products/all_products.html', context)


def home(request):
    """Страница-1: Главная страница с поиском и категориями товаров"""
    search_query = request.GET.get('search', '')
    product_types = ProductType.objects.all().order_by('type_id')
    
    # Поиск товаров (без учета регистра)
    products = None
    if search_query:
        # Создаем несколько вариантов поискового запроса
        search_variants = [
            search_query,
            search_query.lower(),
            search_query.upper(),
            search_query.capitalize(),
        ]
        
        # Создаем Q объекты для каждого варианта
        search_q = Q()
        for variant in search_variants:
            search_q |= Q(name__icontains=variant) | Q(description__icontains=variant)
        
        products = Product.objects.filter(search_q).distinct()
    
    context = {
        'product_types': product_types,
        'search_query': search_query,
        'products': products,
    }
    return render(request, 'products/home.html', context)


def product_type_detail(request, type_id):
    """Страница-2: Просмотр подтипов(групп) товара для выбранной категории(типа)"""
    product_type = get_object_or_404(ProductType, type_id=type_id)
    subtypes = ProductSubtype.objects.filter(product_type_id=type_id).order_by('subtype_id')
    
    # Проверяем, пришли ли мы из магазина
    from_shop = request.GET.get('from_shop')
    shop_id = request.GET.get('shop_id')
    
    context = {
        'product_type': product_type,
        'subtypes': subtypes,
        'from_shop': from_shop,
        'shop_id': shop_id,
    }
    return render(request, 'products/product_type_detail.html', context)


def product_subtype_detail(request, subtype_id):
    """Страница-3: Просмотр подтипа(группы) товаров"""
    subtype = get_object_or_404(ProductSubtype, subtype_id=subtype_id)
    # Получаем тип товара по product_type_id
    product_type = get_object_or_404(ProductType, type_id=subtype.product_type_id)
    products = Product.objects.filter(product_subtype_id=subtype_id)
    
    # Группировка по названию (name, product_type_id, product_subtype_id)
    grouped = {}
    for prod in products:
        key = (prod.name, prod.product_type_id, prod.product_subtype_id)
        if key not in grouped:
            grouped[key] = {
                'name': prod.name,
                'description': prod.description,
                'product_type_id': prod.product_type_id,
                'product_subtype_id': prod.product_subtype_id,
                'items': []
            }
        grouped[key]['items'].append(prod)
    
    # Обогащаем группы данными по ценам и магазинам
    grouped_list = []
    for g in grouped.values():
        price_to_shops = {}
        for item in g['items']:
            price = float(item.price)
            if price not in price_to_shops:
                price_to_shops[price] = []
            # Добавляем магазин с этой ценой
            shop = item.product_shop_id
            if shop not in price_to_shops[price]:
                price_to_shops[price].append(shop)
        
        prices_sorted = sorted(price_to_shops.keys())
        shops_by_price = []
        for p in prices_sorted:
            # Сортируем магазины по имени
            shops_sorted = sorted(price_to_shops[p], key=lambda s: s.name)
            shops_by_price.append({'price': p, 'shops': shops_sorted})
        
        g['prices'] = prices_sorted
        g['min_price'] = prices_sorted[0] if prices_sorted else None
        g['max_price'] = prices_sorted[-1] if prices_sorted else None
        g['shops_by_price'] = shops_by_price
        grouped_list.append(g)
    
    # Общее количество уникальных товаров в подтипе (до пагинации)
    total_products_count = len(grouped_list)
    
    # Сортировка групп по цене (минимальная цена)
    grouped_list.sort(key=lambda x: x['min_price'] if x['min_price'] else 0)
    
    # Пагинация групп
    paginator = Paginator(grouped_list, 6)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'subtype': subtype,
        'product_type': product_type,
        'page_obj': page_obj,
        'groups': page_obj,
        'total_products_count': total_products_count,
    }
    return render(request, 'products/product_subtype_detail.html', context)


def product_detail(request, product_id, shop_id=None):
    """Страница-4: Карточка товара"""
    product = get_object_or_404(Product, id=product_id)
    
    # Получаем тип и подтип товара
    product_type = get_object_or_404(ProductType, type_id=product.product_type_id)
    product_subtype = get_object_or_404(ProductSubtype, subtype_id=product.product_subtype_id)
    
    # Проверяем, пришли ли мы из магазина
    from_shop = request.GET.get('from_shop') or (shop_id is not None)
    if shop_id is None:
        shop_id = request.GET.get('shop_id')
    original_shop = None
    if shop_id:
        try:
            original_shop = Shop.objects.get(id=shop_id)
        except:
            pass
    
    # Все товары с таким же name, product_type_id, product_subtype_id
    related_products = Product.objects.filter(
        name=product.name,
        product_type_id=product.product_type_id,
        product_subtype_id=product.product_subtype_id
    )
    
    # Собираем список магазинов с ценами
    shop_price_list = []
    seen = set()
    for prod in related_products:
        prod_shop = prod.product_shop_id
        price = float(prod.price)
        key = (prod_shop.id, price)
        if key not in seen:
            shop_price_list.append({'shop': prod_shop, 'price': price})
            seen.add(key)
    
    # Сортируем по цене
    shop_price_list.sort(key=lambda x: x['price'])
    
    # Вычисляем агрегаты для шаблона
    prices = [sp['price'] for sp in shop_price_list]
    minprice = min(prices) if prices else None
    maxprice = max(prices) if prices else None
    many_shops = len(shop_price_list) > 5
    
    # Похожие товары: другие товары из той же группы (подтипа)
    # Исключаем товары с таким же именем и текущий товар
    similar_products_qs = Product.objects.filter(
        product_subtype_id=product.product_subtype_id
    ).exclude(
        name=product.name
    ).exclude(
        id=product.id
    ).order_by('price', '-created_at')
    
    # Получаем уникальные товары по имени (берем первый для каждого имени)
    seen_names = set()
    similar_products = []
    for prod in similar_products_qs:
        if prod.name not in seen_names:
            similar_products.append(prod)
            seen_names.add(prod.name)
            if len(similar_products) >= 3:  # Ограничиваем до 3 товаров
                break
    
    context = {
        'product': product,
        'product_type': product_type,
        'product_subtype': product_subtype,
        'shop': original_shop,
        'shop_price_list': shop_price_list,
        'minprice': minprice,
        'maxprice': maxprice,
        'many_shops': many_shops,
        'from_shop': from_shop,
        'shop_id': shop_id,
        'similar_products': similar_products,
    }
    return render(request, 'products/product_detail.html', context)


def shops(request):
    """Страница-5: Все магазины"""
    search_query = request.GET.get('search', '')
    shops_list = Shop.objects.all()
    
    if search_query:
        # Создаем несколько вариантов поискового запроса
        search_variants = [
            search_query,
            search_query.lower(),
            search_query.upper(),
            search_query.capitalize(),
        ]
        
        # Создаем Q объекты для каждого варианта
        search_q = Q()
        for variant in search_variants:
            search_q |= Q(name__icontains=variant) | Q(address__icontains=variant)
        
        shops_list = shops_list.filter(search_q)
    
    # Для каждого магазина получаем типы товаров
    shops_with_types = []
    for shop in shops_list:
        shop_product_types = ShopProductType.objects.filter(shop=shop)
        type_ids = [spt.product_type_id for spt in shop_product_types]
        types = ProductType.objects.filter(type_id__in=type_ids)
        shops_with_types.append({
            'shop': shop,
            'types': types
        })
    
    context = {
        'shops_with_types': shops_with_types,
        'search_query': search_query,
    }
    return render(request, 'products/shops.html', context)


def shop_detail(request, shop_id):
    """Страница-6: Магазин"""
    shop = get_object_or_404(Shop, id=shop_id)
    
    # Получаем типы товаров через ShopProductType
    shop_product_types = ShopProductType.objects.filter(shop=shop)
    type_ids = [spt.product_type_id for spt in shop_product_types]
    product_types = ProductType.objects.filter(type_id__in=type_ids).order_by('type_id')
    
    context = {
        'shop': shop,
        'product_types': product_types,
    }
    return render(request, 'products/shop_detail.html', context)


def shop_products(request, shop_id, type_id):
    """Страница-7: Категория товаров в магазине"""
    shop = get_object_or_404(Shop, id=shop_id)
    product_type = get_object_or_404(ProductType, type_id=type_id)
    
    # Получаем товары этого типа в данном магазине
    products = Product.objects.filter(
        product_shop_id=shop,
        product_type_id=type_id
    ).order_by('price')
    
    # Получаем подтипы для отображения
    product_subtypes = {}
    for product in products:
        if product.product_subtype_id not in product_subtypes:
            try:
                product_subtypes[product.product_subtype_id] = ProductSubtype.objects.get(subtype_id=product.product_subtype_id)
            except:
                product_subtypes[product.product_subtype_id] = None
    
    # Получаем типы товаров магазина для отображения
    shop_product_types = ShopProductType.objects.filter(shop=shop)
    shop_type_ids = [spt.product_type_id for spt in shop_product_types]
    shop_types = ProductType.objects.filter(type_id__in=shop_type_ids)
    
    # Количество товаров
    n = products.count()
    
    # Если n < 7, показываем все товары
    if n < 7:
        # Пагинация
        paginator = Paginator(products, 6)
        page_number = request.GET.get('page')
        page_obj = paginator.get_page(page_number)
        
        context = {
            'shop': shop,
            'product_type': product_type,
            'page_obj': page_obj,
            'products': page_obj,
            'product_subtypes': product_subtypes,
            'shop_types': shop_types,
            'show_all': True,
        }
        return render(request, 'products/shop_products.html', context)
    else:
        # Переход на страницу-2 (подтипы)
        # Редирект на страницу подтипов с флагом from_shop
        from django.urls import reverse
        url = reverse('products:product_type_detail', kwargs={'type_id': type_id})
        url += f'?from_shop=1&shop_id={shop_id}'
        return redirect(url)

# Декоратор для менеджерских операций (роль sales_executive)
def manager_required(view_func):
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return HttpResponseForbidden()
        try:
            profile = request.user.userprofile
        except Exception:
            return HttpResponseForbidden()
        if profile.role != 'sales_executive':
            return HttpResponseForbidden()
        return view_func(request, *args, **kwargs)
    return _wrapped_view

@login_required
@manager_required
def management_entry(request):
    # Страница выбора режима менеджером
    return render(request, 'products/manager_entry.html')

@login_required
@manager_required
def add_product_select_type(request):
    """Стр-2: Выбор категории товара для добавления"""
    profile = request.user.userprofile
    
    # Получаем типы товаров, доступные для магазинов фирмы
    shop_ids = Shop.objects.filter(firm=profile.firm).values_list('id', flat=True)
    shop_product_types = ShopProductType.objects.filter(shop_id__in=shop_ids)
    type_ids = shop_product_types.values_list('product_type_id', flat=True).distinct()
    product_types = ProductType.objects.filter(type_id__in=type_ids).order_by('type_id')
    
    return render(request, 'products/manager_add_select_type.html', {
        'product_types': product_types
    })

@login_required
@manager_required
def add_product_form(request, product_type_id):
    """Стр-3: Форма ввода данных о новом товаре"""
    profile = request.user.userprofile
    product_type = get_object_or_404(ProductType, type_id=product_type_id)
    
    # Проверяем, что тип товара доступен для магазинов фирмы
    shop_ids = Shop.objects.filter(firm=profile.firm).values_list('id', flat=True)
    shop_product_types = ShopProductType.objects.filter(shop_id__in=shop_ids, product_type_id=product_type_id)
    if not shop_product_types.exists():
        messages.error(request, 'Данная категория товара не доступна для магазинов вашей фирмы.')
        return redirect('products:add_product')
    
    # Получаем доступные магазины фирмы с данным типом товара
    available_shops_qs = Shop.objects.filter(
        firm=profile.firm,
        shop_product_types__product_type_id=product_type_id
    ).distinct().order_by('id')
    
    if request.method == 'POST':
        form = ProductCreationForm(request.POST, user=request.user, product_type_id=product_type_id)
        shop_numbers_str = request.POST.get('shop_numbers', '').strip()
        
        if form.is_valid():
            # Парсим номера магазинов
            selected_shops, shop_error = parse_shop_numbers(shop_numbers_str, available_shops_qs)
            
            if shop_error:
                return render(request, 'products/manager_add_product.html', {
                    'form': form,
                    'product_type': product_type,
                    'available_shops': available_shops_qs,
                    'shop_numbers_error': shop_error,
                })
            
            if not selected_shops:
                messages.error(request, "Выберите хотя бы один магазин для добавления товара.")
                return render(request, 'products/manager_add_product.html', {
                    'form': form,
                    'product_type': product_type,
                    'available_shops': available_shops_qs,
                    'shop_numbers_error': "Выберите хотя бы один магазин.",
                })
            
            # Получаем данные из формы
            name = form.cleaned_data['name']
            description = form.cleaned_data['description']
            price = form.cleaned_data['price']
            image = form.cleaned_data.get('image')
            product_subtype_id = form.cleaned_data['product_subtype_id'].subtype_id
            
            # 1) Проверяем, есть ли такой товар в магазинах фирмы
            existing_products = Product.objects.filter(
                name=name,
                product_type_id=product_type_id,
                product_subtype_id=product_subtype_id,
                product_shop_id__firm=profile.firm
            )
            if existing_products.exists():
                messages.error(request, f'Товар "{name}" уже существует в магазинах вашей фирмы. Используйте коррекцию для изменения.')
                return render(request, 'products/manager_add_product.html', {
                    'form': form,
                    'product_type': product_type
                })
            
            # 2) Проверяем, разрешен ли тип товара для каждого выбранного магазина
            errors = []
            for shop in selected_shops:
                if shop.firm != profile.firm:
                    errors.append(f'Магазин "{shop.name}" не принадлежит вашей фирме.')
                    continue
                if not ShopProductType.objects.filter(shop=shop, product_type_id=product_type_id).exists():
                    errors.append(f'Категория "{product_type.name}" не разрешена для магазина "{shop.name}".')
            
            if errors:
                for error in errors:
                    messages.error(request, error)
                return render(request, 'products/manager_add_product.html', {
                    'form': form,
                    'product_type': product_type
                })
            
            # 3) Проверяем и добавляем подтипы в shop_product_subtypes если нужно
            created_products = []
            for shop in selected_shops:
                # Проверяем, есть ли подтип в магазине
                if not ShopProductSubtype.objects.filter(shop=shop, subtype_id=product_subtype_id).exists():
                    ShopProductSubtype.objects.create(
                        shop=shop,
                        subtype_id=product_subtype_id,
                        type_id=product_type_id
                    )
                
                # 4) Создаем товар для магазина
                # Все товары с одинаковым именем будут использовать одно и то же изображение
                # благодаря функции product_image_upload_to
                product = Product.objects.create(
                    name=name,
                    description=description,
                    price=price,
                    image=image,
                    product_type_id=product_type_id,
                    product_subtype_id=product_subtype_id,
                    product_shop_id=shop
                )
                created_products.append(product)
            
            shop_names = [p.product_shop_id.name for p in created_products]
            messages.success(request, f'Товар "{name}" успешно добавлен в {len(created_products)} магазин(ов): {", ".join(shop_names)}. Цена: {price} ₽.')
            return render(request, 'products/manager_add_product_done.html', {
                'product': created_products[0] if created_products else None,
                'products_count': len(created_products),
                'shop_names': shop_names,
                'price': price
            })
    else:
        form = ProductCreationForm(user=request.user, product_type_id=product_type_id)
    
    return render(request, 'products/manager_add_product.html', {
        'form': form,
        'product_type': product_type,
        'available_shops': available_shops_qs,
    })

@login_required
@manager_required
def edit_product(request):
    # Будет реализовано далее
    return render(request, 'products/manager_edit_product.html')

@login_required
@manager_required
def delete_product(request):
    # Будет реализовано далее
    return render(request, 'products/manager_delete_product.html')

@login_required
@manager_required
def edit_select_shop(request):
    # Менеджер видит только свои магазины
    shops = request.user.userprofile.firm.shops.all() if request.user.userprofile.firm else []
    return render(request, 'products/manager_edit_select_shop.html', {'shops': shops})

@login_required
@manager_required
def edit_select_type(request, shop_id):
    # Проверка: shop принадлежит фирме менеджера
    shop = get_object_or_404(Shop, pk=shop_id, firm=request.user.userprofile.firm)
    shop_product_types = ShopProductType.objects.filter(shop=shop)
    type_ids = [spt.product_type_id for spt in shop_product_types]
    types = ProductType.objects.filter(type_id__in=type_ids)
    return render(request, 'products/manager_edit_select_type.html', {'shop': shop, 'types': types})

@login_required
@manager_required
def edit_select_group(request, shop_id, type_id):
    shop = get_object_or_404(Shop, pk=shop_id, firm=request.user.userprofile.firm)
    type_obj = get_object_or_404(ProductType, type_id=type_id)
    groups = ProductSubtype.objects.filter(product_type_id=type_id)
    return render(request, 'products/manager_edit_select_group.html', {'shop': shop, 'type': type_obj, 'groups': groups})

@login_required
@manager_required
def edit_select_product(request, shop_id, type_id, group_id):
    shop = get_object_or_404(Shop, pk=shop_id, firm=request.user.userprofile.firm)
    type_obj = get_object_or_404(ProductType, type_id=type_id)
    group = get_object_or_404(ProductSubtype, subtype_id=group_id)
    products = Product.objects.filter(
        product_shop_id=shop,
        product_type_id=type_id,
        product_subtype_id=group_id
    )
    return render(request, 'products/manager_edit_select_product.html', {'shop': shop, 'type': type_obj, 'group': group, 'products': products})

@login_required
@manager_required
def edit_product_form(request, product_id):
    profile = request.user.userprofile
    product = get_object_or_404(Product, id=product_id)
    # Проверяем, что магазин товара принадлежит фирме менеджера
    if product.product_shop_id.firm != profile.firm:
        return HttpResponseForbidden()
    
    # Получаем доступные магазины фирмы с данным типом товара
    available_shops_qs = Shop.objects.filter(
        firm=profile.firm,
        shop_product_types__product_type_id=product.product_type_id
    ).distinct().order_by('id')
    
    if request.method == 'POST':
        form = ProductCreationForm(request.POST, instance=product, user=request.user, product_type_id=product.product_type_id)
        shop_numbers_str = request.POST.get('shop_numbers', '').strip()
        
        if form.is_valid():
            # Парсим номера магазинов
            selected_shops, shop_error = parse_shop_numbers(shop_numbers_str, available_shops_qs)
            
            if shop_error:
                # Возвращаем форму с ошибкой
                product_type = get_object_or_404(ProductType, type_id=product.product_type_id)
                return render(request, 'products/manager_edit_product_form.html', {
                    'form': form,
                    'product': product,
                    'product_type': product_type,
                    'available_shops': available_shops_qs,
                    'shop_numbers_error': shop_error,
                })
            
            if not selected_shops:
                messages.error(request, "Выберите хотя бы один магазин для коррекции.")
                product_type = get_object_or_404(ProductType, type_id=product.product_type_id)
                return render(request, 'products/manager_edit_product_form.html', {
                    'form': form,
                    'product': product,
                    'product_type': product_type,
                    'available_shops': available_shops_qs,
                    'shop_numbers_error': "Выберите хотя бы один магазин.",
                })
            else:
                # Получаем данные из формы
                name = form.cleaned_data['name']
                description = form.cleaned_data['description']
                price = form.cleaned_data['price']
                image = form.cleaned_data.get('image') or product.image  # Выбранное изображение из формы
                product_subtype_id = form.cleaned_data['product_subtype_id'].subtype_id
                
                # Обрабатываем каждый выбранный магазин
                updated_count = 0
                created_count = 0
                original_shop = product.product_shop_id
                
                # Проверяем, изменились ли параметры товара (имя или подтип)
                name_changed = (product.name != name)
                params_changed = (name_changed or product.product_subtype_id != product_subtype_id)
                
                for shop in selected_shops:
                    # Проверяем, разрешен ли тип для магазина
                    if not ShopProductType.objects.filter(shop=shop, product_type_id=product.product_type_id).exists():
                        continue
                    
                    # Добавляем подтип если нужно
                    ShopProductSubtype.objects.get_or_create(
                        shop=shop,
                        subtype_id=product_subtype_id,
                        defaults={'type_id': product.product_type_id}
                    )
                    
                    # Специальная обработка для оригинального магазина
                    if shop == original_shop:
                        if not params_changed:
                            # Параметры не изменились - обновляем оригинальный товар
                            product.description = description
                            product.price = price
                            if image:
                                product.image = image
                            product.save()
                            updated_count += 1
                        else:
                            # Параметры изменились - создаем новый товар с новыми параметрами
                            # Оригинальный товар удалим позже
                            Product.objects.create(
                                name=name,
                                description=description,
                                price=price,
                                image=image,
                                product_type_id=product.product_type_id,
                                product_subtype_id=product_subtype_id,
                                product_shop_id=shop
                            )
                            created_count += 1
                    else:
                        # Для других магазинов - обычная логика
                        existing_product = Product.objects.filter(
                            product_shop_id=shop,
                            product_type_id=product.product_type_id,
                            product_subtype_id=product_subtype_id,
                            name=name
                        ).first()
                        
                        if existing_product:
                            # Обновляем существующий товар
                            existing_product.description = description
                            existing_product.price = price
                            if image:
                                existing_product.image = image
                            existing_product.save()
                            updated_count += 1
                        else:
                            # Создаем новый товар
                            Product.objects.create(
                                name=name,
                                description=description,
                                price=price,
                                image=image,
                                product_type_id=product.product_type_id,
                                product_subtype_id=product_subtype_id,
                                product_shop_id=shop
                            )
                            created_count += 1
                
                # Удаляем оригинальный товар только в следующих случаях:
                # 1. Если оригинальный магазин НЕ выбран - удаляем оригинальный товар
                # 2. Если параметры изменились (имя или подтип) И оригинальный магазин выбран - удаляем оригинальный товар (создан новый с новыми параметрами)
                # Если оригинальный магазин выбран И параметры не изменились - НЕ удаляем (товар уже обновлен выше)
                if original_shop not in selected_shops:
                    # Оригинальный магазин не выбран - удаляем оригинальный товар
                    product.delete()
                elif params_changed and original_shop in selected_shops:
                    # Параметры изменились И оригинальный магазин выбран - удаляем оригинальный товар (создан новый с новыми параметрами)
                    product.delete()
                
                total_count = updated_count + created_count
                message = f"Товар скорректирован для {total_count} магазин(ов) (обновлено: {updated_count}, создано: {created_count})."
                
                # Находим обновленный или созданный товар для отображения
                result_product = Product.objects.filter(
                    name=name,
                    product_type_id=product.product_type_id,
                    product_subtype_id=product_subtype_id,
                    product_shop_id__firm=profile.firm
                ).first()
                
                if result_product:
                    # Получаем все магазины, где есть этот товар
                    shops_with_product = Product.objects.filter(
                        name=name,
                        product_type_id=product.product_type_id,
                        product_subtype_id=product_subtype_id,
                        product_shop_id__firm=profile.firm
                    ).select_related('product_shop_id')
                    
                    shops_list = []
                    for p in shops_with_product:
                        shops_list.append({
                            'name': p.product_shop_id.name,
                            'address': p.product_shop_id.address,
                            'price': p.price
                        })
                    
                    product_type = get_object_or_404(ProductType, type_id=product.product_type_id)
                    product_subtype = get_object_or_404(ProductSubtype, subtype_id=product_subtype_id)
                    
                    return render(request, 'products/manager_edit_product_success.html', {
                        'product': result_product,
                        'product_type': product_type,
                        'product_subtype': product_subtype,
                        'message': message,
                        'shops_list': shops_list if len(shops_list) > 1 else None
                    })
                
                # Если не удалось найти товар, перенаправляем на панель
                messages.success(request, message)
                return redirect('products:manager_entry')
    else:
        form = ProductCreationForm(instance=product, user=request.user, product_type_id=product.product_type_id)
    
    # Получаем тип товара для отображения
    product_type = get_object_or_404(ProductType, type_id=product.product_type_id)
    
    return render(request, 'products/manager_edit_product_form.html', {
        'form': form,
        'product': product,
        'product_type': product_type,
        'available_shops': available_shops_qs,
    })

# --- ПОХОЖИЕ ЗАГЛУШКИ ДЛЯ УДАЛЕНИЯ ---
@login_required
@manager_required
def delete_select_shop(request):
    shops = request.user.userprofile.firm.shops.all() if request.user.userprofile.firm else []
    return render(request, 'products/manager_delete_select_shop.html', {'shops': shops})

@login_required
@manager_required
def delete_select_type(request, shop_id):
    shop = get_object_or_404(Shop, pk=shop_id, firm=request.user.userprofile.firm)
    shop_product_types = ShopProductType.objects.filter(shop=shop)
    type_ids = [spt.product_type_id for spt in shop_product_types]
    types = ProductType.objects.filter(type_id__in=type_ids)
    return render(request, 'products/manager_delete_select_type.html', {'shop': shop, 'types': types})

@login_required
@manager_required
def delete_select_group(request, shop_id, type_id):
    shop = get_object_or_404(Shop, pk=shop_id, firm=request.user.userprofile.firm)
    type_obj = get_object_or_404(ProductType, type_id=type_id)
    groups = ProductSubtype.objects.filter(product_type_id=type_id)
    return render(request, 'products/manager_delete_select_group.html', {'shop': shop, 'type': type_obj, 'groups': groups})

@login_required
@manager_required
def delete_select_product(request, shop_id, type_id, group_id):
    shop = get_object_or_404(Shop, pk=shop_id, firm=request.user.userprofile.firm)
    type_obj = get_object_or_404(ProductType, type_id=type_id)
    group = get_object_or_404(ProductSubtype, subtype_id=group_id)
    products = Product.objects.filter(
        product_shop_id=shop,
        product_type_id=type_id,
        product_subtype_id=group_id
    )
    return render(request, 'products/manager_delete_select_product.html', {'shop': shop, 'type': type_obj, 'group': group, 'products': products})

@login_required
@manager_required
def delete_product_form(request, product_id):
    profile = request.user.userprofile
    product = get_object_or_404(Product, id=product_id)
    # Проверяем, что магазин товара принадлежит фирме менеджера
    if product.product_shop_id.firm != profile.firm:
        return HttpResponseForbidden()
    
    # Получаем тип и подтип товара для отображения
    product_type = get_object_or_404(ProductType, type_id=product.product_type_id)
    product_subtype = get_object_or_404(ProductSubtype, subtype_id=product.product_subtype_id)
    
    # Получаем все магазины фирмы, где есть этот товар
    shops_with_product = Shop.objects.filter(
        firm=profile.firm,
        products__name=product.name,
        products__product_type_id=product.product_type_id,
        products__product_subtype_id=product.product_subtype_id
    ).distinct().order_by('id')
    
    if request.method == 'POST':
        shop_numbers_str = request.POST.get('shop_numbers', '').strip()
        
        # Парсим номера магазинов
        selected_shops, shop_error = parse_shop_numbers(shop_numbers_str, shops_with_product)
        
        if shop_error:
            return render(request, 'products/manager_delete_product_form.html', {
                'product': product,
                'product_type': product_type,
                'product_subtype': product_subtype,
                'shops_with_product': shops_with_product,
                'shop_numbers_error': shop_error,
            })
        
        if not selected_shops:
            messages.error(request, "Выберите хотя бы один магазин для удаления.")
            return render(request, 'products/manager_delete_product_form.html', {
                'product': product,
                'product_type': product_type,
                'product_subtype': product_subtype,
                'shops_with_product': shops_with_product,
                'shop_numbers_error': "Выберите хотя бы один магазин.",
            })
        
        # Удаляем товар из выбранных магазинов
        deleted_count = Product.objects.filter(
            name=product.name,
            product_type_id=product.product_type_id,
            product_subtype_id=product.product_subtype_id,
            product_shop_id__in=selected_shops
        ).delete()[0]
        
        shop_names = [shop.name for shop in selected_shops]
        messages.success(request, f"Товар удален из {deleted_count} магазин(ов): {', '.join(shop_names)}.")
        return redirect('products:manager_entry')
    
    return render(request, 'products/manager_delete_product_form.html', {
        'product': product,
        'product_type': product_type,
        'product_subtype': product_subtype,
        'shops_with_product': shops_with_product,
    })

@login_required
@manager_required
def report_firm(request):
    firm = request.user.userprofile.firm
    # Собрать группы по name+subtype внутри фирмы
    shops = firm.shops.all()
    products = Product.objects.filter(product_shop_id__in=shops)
    grouped = {}
    for p in products:
        key = (p.name, p.product_subtype_id)
        if key not in grouped:
            # Получаем тип и подтип по ID
            try:
                type_obj = ProductType.objects.get(type_id=p.product_type_id)
                subtype_obj = ProductSubtype.objects.get(subtype_id=p.product_subtype_id)
            except:
                type_obj = None
                subtype_obj = None
            grouped[key] = {
                'name': p.name,
                'subtype': subtype_obj,
                'type': type_obj,
                'prices': set(),
                'shops': set(),
            }
        grouped[key]['prices'].add(float(p.price))
        grouped[key]['shops'].add(p.product_shop_id.name)
    
    rows = []
    for g in grouped.values():
        price_list = sorted(g['prices'])
        min_price = price_list[0] if price_list else None
        max_price = price_list[-1] if price_list else None
        rows.append({
            'name': g['name'],
            'type': g['type'].name if g['type'] else '',
            'subtype': g['subtype'].name if g['subtype'] else '',
            'min_price': min_price,
            'max_price': max_price,
            'num_prices': len(price_list),
            'num_shops': len(g['shops']),
            'shops': ', '.join(sorted(g['shops'])),
        })
    rows.sort(key=lambda r: (r['type'], r['subtype'], r['name']))
    return render(request, 'products/manager_report_firm.html', {'rows': rows, 'firm': firm})

@login_required
@manager_required
def report_firm_csv(request):
    response = HttpResponse(content_type='text/csv; charset=utf-8')
    response['Content-Disposition'] = 'attachment; filename="report_firm.csv"'
    writer = csv.writer(response)
    writer.writerow(['Наименование', 'Тип', 'Группа', 'Мин. цена', 'Макс. цена', 'Кол-во цен', 'Кол-во магаз.', 'Магазины'])
    firm = request.user.userprofile.firm
    shops = firm.shops.all()
    products = Product.objects.filter(product_shop_id__in=shops)
    grouped = {}
    for p in products:
        key = (p.name, p.product_subtype_id)
        if key not in grouped:
            try:
                type_obj = ProductType.objects.get(type_id=p.product_type_id)
                subtype_obj = ProductSubtype.objects.get(subtype_id=p.product_subtype_id)
            except:
                type_obj = None
                subtype_obj = None
            grouped[key] = {'name': p.name, 'type': type_obj.name if type_obj else '', 'subtype': subtype_obj.name if subtype_obj else '', 'prices': set(), 'shops': set()}
        grouped[key]['prices'].add(float(p.price))
        grouped[key]['shops'].add(p.product_shop_id.name)
    for g in sorted(grouped.values(), key=lambda x: (x['type'], x['subtype'], x['name'])):
        prices = sorted(g['prices'])
        writer.writerow([
            g['name'], g['type'], g['subtype'],
            prices[0] if prices else '', prices[-1] if prices else '',
            len(prices), len(g['shops']), ', '.join(sorted(g['shops']))
        ])
    return response

@login_required
@manager_required
def report_shops(request):
    firm = request.user.userprofile.firm
    shops = firm.shops.all()
    # Для каждого магазина: список товаров (name+subtype) с ценой именно в этом магазине
    data = []
    for shop in shops:
        shop_rows = []
        prods = Product.objects.filter(product_shop_id=shop)
        for p in prods:
            try:
                type_obj = ProductType.objects.get(type_id=p.product_type_id)
                subtype_obj = ProductSubtype.objects.get(subtype_id=p.product_subtype_id)
            except:
                type_obj = None
                subtype_obj = None
            shop_rows.append({
                'name': p.name,
                'type': type_obj.name if type_obj else '',
                'subtype': subtype_obj.name if subtype_obj else '',
                'price': float(p.price),
            })
        shop_rows.sort(key=lambda r: (r['type'], r['subtype'], r['name']))
        data.append({'shop': shop, 'rows': shop_rows})
    return render(request, 'products/manager_report_shops.html', {'data': data, 'firm': firm})

@login_required
@manager_required
def report_shops_csv(request):
    response = HttpResponse(content_type='text/csv; charset=utf-8')
    response['Content-Disposition'] = 'attachment; filename="report_shops.csv"'
    writer = csv.writer(response)
    writer.writerow(['Магазин', 'Адрес', 'Тип', 'Группа', 'Наименование', 'Цена'])
    firm = request.user.userprofile.firm
    shops = firm.shops.all()
    for shop in shops:
        prods = Product.objects.filter(product_shop_id=shop)
        for p in prods:
            try:
                type_obj = ProductType.objects.get(type_id=p.product_type_id)
                subtype_obj = ProductSubtype.objects.get(subtype_id=p.product_subtype_id)
            except:
                type_obj = None
                subtype_obj = None
            writer.writerow([shop.name, shop.address, type_obj.name if type_obj else '', subtype_obj.name if subtype_obj else '', p.name, float(p.price)])
    return response


@login_required
@manager_required
def select_image(request):
    """
    Страница выбора изображения из директории media/products.
    Показывает галерею миниатюр с пагинацией и поиском.
    """
    # Получаем все доступные изображения
    all_images = get_available_images()
    
    # Поиск по имени файла
    search_query = request.GET.get('search', '').strip()
    if search_query:
        # Фильтруем изображения по части имени файла (LIKE)
        filtered_images = [
            (path, filename) for path, filename in all_images
            if search_query.lower() in filename.lower()
        ]
    else:
        filtered_images = all_images
    
    # Пагинация: 30 изображений на странице
    paginator = Paginator(filtered_images, 30)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)
    
    # Преобразуем в список словарей для удобства в шаблоне
    images_list = []
    for path, filename in page_obj:
        # Формируем URL для изображения
        image_url = f'/media/{path}'
        images_list.append({
            'path': path,
            'filename': filename,
            'url': image_url
        })
    
    context = {
        'images': images_list,
        'page_obj': page_obj,
        'search_query': search_query,
        'total_images': len(filtered_images),
    }
    
    return render(request, 'products/manager_select_image.html', context)
