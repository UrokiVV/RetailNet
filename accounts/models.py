from django.db import models
from django.contrib.auth.models import User


class UserProfile(models.Model):
    """Профиль пользователя с ролями"""
    ROLE_CHOICES = [
        ('user', 'Пользователь'),
        ('sales_executive', 'Менеджер'),
        ('admin', 'Администратор'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, verbose_name="Пользователь")
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='user', verbose_name="Роль")
    firm = models.ForeignKey('products.Firm', on_delete=models.CASCADE, null=True, blank=True, verbose_name="Фирма")
    
    class Meta:
        verbose_name = "Профиль пользователя"
        verbose_name_plural = "Профили пользователей"
    
    def __str__(self):
        return f"{self.user.username} - {self.get_role_display()}"