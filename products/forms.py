from django import forms
from .models import Product, ProductType, ProductSubtype, Shop, ShopProductType
import os
from django.conf import settings


def get_available_images():
    """
    Получает список доступных изображений из директории media/products.
    Возвращает список кортежей (путь, имя_файла) для использования в ChoiceField.
    """
    images = []
    media_products_path = os.path.join(settings.MEDIA_ROOT, 'products')
    
    if os.path.exists(media_products_path):
        # Получаем все файлы из директории
        for filename in os.listdir(media_products_path):
            file_path = os.path.join(media_products_path, filename)
            # Проверяем, что это файл (не директория) и это изображение
            if os.path.isfile(file_path):
                # Проверяем расширение файла
                ext = filename.split('.')[-1].lower() if '.' in filename else ''
                if ext in ['jpg', 'jpeg', 'png', 'gif', 'webp', 'bmp']:
                    # Сохраняем путь как products/filename для использования в модели
                    image_path = f'products/{filename}'
                    images.append((image_path, filename))
    
    # Сортируем по имени файла
    images.sort(key=lambda x: x[1])
    return images


class ProductCreationForm(forms.ModelForm):
    # Кастомные поля для выбора типа и подтипа по их ID
    product_subtype_id = forms.ModelChoiceField(
        queryset=ProductSubtype.objects.none(),  # Будет заполнено в __init__
        label="Группа (подтип)",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    shops = forms.ModelMultipleChoiceField(
        queryset=Shop.objects.none(),  # Будет заполнено в __init__
        label="Магазины, в которые поступит товар",
        widget=forms.CheckboxSelectMultiple(attrs={'class': 'form-check-input'}),
        required=False  # Будет проверяться в view при режиме "partial"
    )
    
    class Meta:
        model = Product
        fields = ['name', 'description', 'price', 'image']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'image': forms.Select(attrs={'class': 'form-select'}),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        product_type_id = kwargs.pop('product_type_id', None)
        super().__init__(*args, **kwargs)
        
        # Поле изображения - скрытое поле для хранения пути
        self.fields['image'].widget = forms.HiddenInput()
        self.fields['image'].required = False
        self.fields['image'].label = "Изображение товара"
        
        # Ограничиваем магазины только магазинами фирмы менеджера
        if user and user.is_authenticated and hasattr(user, 'userprofile') and user.userprofile.firm:
            # Фильтруем магазины: только те, у которых есть выбранный тип товара
            if product_type_id:
                shops_with_type = ShopProductType.objects.filter(
                    shop__firm=user.userprofile.firm,
                    product_type_id=product_type_id
                ).values_list('shop_id', flat=True)
                self.fields['shops'].queryset = Shop.objects.filter(id__in=shops_with_type)
            else:
                self.fields['shops'].queryset = Shop.objects.filter(firm=user.userprofile.firm)
            
            # Фильтруем подтипы по выбранному типу
            if product_type_id:
                self.fields['product_subtype_id'].queryset = ProductSubtype.objects.filter(
                    product_type_id=product_type_id
                ).order_by('subtype_id')
            else:
                # Для редактирования - используем текущий тип товара
                if self.instance and self.instance.pk:
                    self.fields['product_subtype_id'].queryset = ProductSubtype.objects.filter(
                        product_type_id=self.instance.product_type_id
                    )
                else:
                    self.fields['product_subtype_id'].queryset = ProductSubtype.objects.none()
        else:
            self.fields['shops'].queryset = Shop.objects.none()
            self.fields['product_subtype_id'].queryset = ProductSubtype.objects.none()
        
        # Если форма редактирования, подгружаем текущие значения
        if self.instance and self.instance.pk:
            self.fields['product_subtype_id'].initial = ProductSubtype.objects.get(
                subtype_id=self.instance.product_subtype_id
            )
            # Для редактирования - показываем текущий магазин
            self.fields['shops'].initial = [self.instance.product_shop_id]
    
    def save(self, commit=True):
        # Для новой формы этот метод не используется напрямую
        # Сохранение происходит в view
        product = super().save(commit=False)
        if self.cleaned_data.get('product_subtype_id'):
            product.product_subtype_id = self.cleaned_data['product_subtype_id'].subtype_id
        if commit:
            product.save()
        return product
