from django.contrib import admin
from .models import Firm, ProductType, ProductSubtype, Shop, ShopProductType, ShopProductSubtype, Product


@admin.register(Firm)
class FirmAdmin(admin.ModelAdmin):
    list_display = ['id', 'name']
    search_fields = ['name']


@admin.register(ProductType)
class ProductTypeAdmin(admin.ModelAdmin):
    list_display = ['type_id', 'name']
    list_filter = ['name']
    search_fields = ['name']
    readonly_fields = ['type_id']  # Автоинкремент, не редактируется


@admin.register(ProductSubtype)
class ProductSubtypeAdmin(admin.ModelAdmin):
    list_display = ['subtype_id', 'name', 'product_type_id']
    list_filter = ['product_type_id']
    search_fields = ['name']
    readonly_fields = ['subtype_id']  # Автоинкремент, не редактируется


@admin.register(Shop)
class ShopAdmin(admin.ModelAdmin):
    list_display = ['name', 'address', 'firm']
    list_filter = ['firm']
    search_fields = ['name', 'address']


@admin.register(ShopProductType)
class ShopProductTypeAdmin(admin.ModelAdmin):
    list_display = ['shop', 'product_type_id']
    list_filter = ['shop', 'product_type_id']
    search_fields = ['shop__name']


@admin.register(ShopProductSubtype)
class ShopProductSubtypeAdmin(admin.ModelAdmin):
    list_display = ['shop', 'subtype_id', 'type_id']
    list_filter = ['shop', 'type_id', 'subtype_id']
    search_fields = ['shop__name']


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'product_type_id', 'product_subtype_id', 'product_shop_id', 'price', 'created_at']
    list_filter = ['product_type_id', 'product_subtype_id', 'product_shop_id', 'created_at']
    search_fields = ['name', 'description']
    readonly_fields = ['created_at', 'updated_at']
