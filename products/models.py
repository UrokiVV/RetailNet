from django.db import models
from django.db.models import Max


class Firm(models.Model):
    """Фирма-клиент компании"""
    name = models.CharField(max_length=200, unique=True, verbose_name="Наименование фирмы")

    class Meta:
        verbose_name = "Фирма"
        verbose_name_plural = "Фирмы"
        ordering = ['name']

    def __str__(self):
        return self.name


class ProductType(models.Model):
    """Тип (категория) товара - только админ может создавать"""
    type_id = models.IntegerField(unique=True, null=True, blank=True, verbose_name="ID типа")
    name = models.CharField(max_length=100, unique=True, verbose_name="Название типа")
    
    def save(self, *args, **kwargs):
        if self.type_id is None:
            # Автоинкремент: берём максимальный type_id + 1
            max_id = ProductType.objects.aggregate(Max('type_id'))['type_id__max']
            self.type_id = (max_id or 0) + 1
        super().save(*args, **kwargs)
    
    class Meta:
        verbose_name = "Тип товара"
        verbose_name_plural = "Типы товаров"
        ordering = ['type_id']
    
    def __str__(self):
        return self.name


class ProductSubtype(models.Model):
    """Подтип (группа) товара - только админ может создавать"""
    subtype_id = models.IntegerField(unique=True, null=True, blank=True, verbose_name="ID подтипа")
    name = models.CharField(max_length=100, unique=True, verbose_name="Название подтипа")
    product_type_id = models.IntegerField(verbose_name="ID типа товара")
    
    def save(self, *args, **kwargs):
        if self.subtype_id is None:
            # Автоинкремент: берём максимальный subtype_id + 1
            max_id = ProductSubtype.objects.aggregate(Max('subtype_id'))['subtype_id__max']
            self.subtype_id = (max_id or 0) + 1
        super().save(*args, **kwargs)
    
    class Meta:
        verbose_name = "Подтип товара"
        verbose_name_plural = "Подтипы товаров"
        ordering = ['subtype_id']
    
    def __str__(self):
        return self.name


class Shop(models.Model):
    """Магазин - только админ может создавать"""
    name = models.CharField(max_length=200, unique=True, verbose_name="Название магазина")
    address = models.CharField(max_length=500, verbose_name="Адрес магазина")
    firm = models.ForeignKey(Firm, on_delete=models.CASCADE, related_name='shops', verbose_name="Фирма")
    
    class Meta:
        verbose_name = "Магазин"
        verbose_name_plural = "Магазины"
        ordering = ['name']
    
    def __str__(self):
        return f"{self.name} - {self.address}"


class ShopProductType(models.Model):
    """Типы товаров по магазинам - только админ может создавать"""
    shop = models.ForeignKey(Shop, on_delete=models.CASCADE, related_name='shop_product_types')
    product_type_id = models.IntegerField(verbose_name="ID типа товара")
    
    class Meta:
        verbose_name = "Тип товара в магазине"
        verbose_name_plural = "Типы товаров в магазинах"
        unique_together = [['shop', 'product_type_id']]
    
    def __str__(self):
        return f"{self.shop.name} - type_id={self.product_type_id}"


class ShopProductSubtype(models.Model):
    """Подтипы товаров по магазинам - создаётся автоматически при добавлении товара"""
    shop = models.ForeignKey(Shop, on_delete=models.CASCADE, related_name='shop_product_subtypes')
    subtype_id = models.IntegerField(verbose_name="ID подтипа")
    type_id = models.IntegerField(verbose_name="ID типа")
    
    class Meta:
        verbose_name = "Подтип товара в магазине"
        verbose_name_plural = "Подтипы товаров в магазинах"
        unique_together = [['shop', 'subtype_id']]
    
    def __str__(self):
        return f"{self.shop.name} - subtype_id={self.subtype_id}"


class Product(models.Model):
    """Товар - менеджер может создавать"""
    name = models.CharField(max_length=200, verbose_name="Название товара")
    description = models.TextField(verbose_name="Описание товара")
    # Изображение хранится как путь к файлу в media/products (файлы загружает администратор)
    image = models.CharField(max_length=500, verbose_name="Изображение товара", null=True, blank=True, 
                             help_text="Путь к изображению в директории media/products (например: products/image.jpg)")
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Цена")
    product_subtype_id = models.IntegerField(verbose_name="ID подтипа")
    product_type_id = models.IntegerField(verbose_name="ID типа")
    product_shop_id = models.ForeignKey(Shop, on_delete=models.CASCADE, related_name='products', verbose_name="Магазин")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")
    
    class Meta:
        verbose_name = "Товар"
        verbose_name_plural = "Товары"
        ordering = ['-created_at']
        unique_together = [['product_shop_id', 'product_type_id', 'product_subtype_id', 'name']]
    
    def __str__(self):
        return self.name
    
    @property
    def image_url(self):
        """Возвращает URL изображения для использования в шаблонах"""
        if self.image:
            # Если путь уже начинается с media/, возвращаем как есть
            if self.image.startswith('media/'):
                return f'/{self.image}'
            # Если путь начинается с products/, добавляем media/
            if self.image.startswith('products/'):
                return f'/media/{self.image}'
            # Иначе добавляем media/products/
            return f'/media/products/{self.image}'
        return None
