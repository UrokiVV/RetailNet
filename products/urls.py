from django.urls import path
from . import views

app_name = 'products'

urlpatterns = [
    path('', views.home, name='home'),
    path('all-products/', views.all_products, name='all_products'),
    path('type/<int:type_id>/', views.product_type_detail, name='product_type_detail'),
    path('subtype/<int:subtype_id>/', views.product_subtype_detail, name='product_subtype_detail'),
    path('product/<int:product_id>/', views.product_detail, name='product_detail'),
    path('product/<int:product_id>/from-shop/<int:shop_id>/', views.product_detail, name='product_detail_from_shop'),
    path('shops/', views.shops, name='shops'),
    path('shop/<int:shop_id>/', views.shop_detail, name='shop_detail'),
    path('shop/<int:shop_id>/type/<int:type_id>/', views.shop_products, name='shop_products'),
]

urlpatterns += [
    path('manager/', views.management_entry, name='manager_entry'),
    path('manager/products/add/', views.add_product_select_type, name='add_product'),
    path('manager/products/add/<int:product_type_id>/', views.add_product_form, name='add_product_form'),
    path('manager/products/edit/', views.edit_product, name='edit_product'),
    path('manager/products/delete/', views.delete_product, name='delete_product'),
    # Коррекция
    path('manager/edit/select-shop/', views.edit_select_shop, name='edit_select_shop'),
    path('manager/edit/<int:shop_id>/type/', views.edit_select_type, name='edit_select_type'),
    path('manager/edit/<int:shop_id>/type/<int:type_id>/group/', views.edit_select_group, name='edit_select_group'),
    path('manager/edit/<int:shop_id>/type/<int:type_id>/group/<int:group_id>/', views.edit_select_product, name='edit_select_product'),
    path('manager/edit/product/<int:product_id>/', views.edit_product_form, name='edit_product_form'),

    # Удаление
    path('manager/delete/select-shop/', views.delete_select_shop, name='delete_select_shop'),
    path('manager/delete/<int:shop_id>/type/', views.delete_select_type, name='delete_select_type'),
    path('manager/delete/<int:shop_id>/type/<int:type_id>/group/', views.delete_select_group, name='delete_select_group'),
    path('manager/delete/<int:shop_id>/type/<int:type_id>/group/<int:group_id>/', views.delete_select_product, name='delete_select_product'),
    path('manager/delete/product/<int:product_id>/', views.delete_product_form, name='delete_product_form'),

    # Reports
    path('manager/reports/firm/', views.report_firm, name='report_firm'),
    path('manager/reports/firm.csv', views.report_firm_csv, name='report_firm_csv'),
    path('manager/reports/shops/', views.report_shops, name='report_shops'),
    path('manager/reports/shops.csv', views.report_shops_csv, name='report_shops_csv'),
    
    # Image selection
    path('manager/select-image/', views.select_image, name='select_image'),
]
