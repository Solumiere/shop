from django.contrib import admin
from django.db import models as m

class Type(m.Model):
    name = m.CharField(max_length=45)
    class Meta:
        managed = False
        db_table = 'type'
        verbose_name = 'Вид сумки'
        verbose_name_plural = 'Виды сумок'
    def __str__(self):
        return self.name

class Material(m.Model):
    name = m.CharField(max_length=45)
    class Meta:
        managed = False
        db_table = 'material'
        verbose_name = 'Материал'
        verbose_name_plural = 'Материалы'
    def __str__(self):
        return self.name

class Manufacturer(m.Model):
    name = m.CharField(max_length=45)
    country = m.CharField(max_length=40)
    class Meta:
        managed = False
        db_table = 'manufacturer'
        verbose_name = 'Производитель'
        verbose_name_plural = 'Производители'
    def __str__(self):
        return self.name

class Color(m.Model):
    name = m.CharField(max_length=45)
    class Meta:
        managed = False
        db_table = 'color'
        verbose_name = 'Цвет'
        verbose_name_plural = 'Цвета'
    def __str__(self):
        return self.name

class Bag(m.Model):
    name = m.CharField('Название', max_length=45)
    description = m.TextField('Описание', blank=True)
    price = m.DecimalField('Цена', max_digits=7, decimal_places=2)
    quantity = m.IntegerField('Количество', default=0)
    release_year = m.IntegerField('Год выпуска', null=True, blank=True)
    clasp_type = m.CharField('Застёжка', max_length=45, blank=True)
    image = m.ImageField('Фото', upload_to='bags/', blank=True, null=True)
    type = m.ForeignKey(Type, on_delete=m.SET_NULL, null=True, verbose_name='Вид')
    material = m.ForeignKey(Material, on_delete=m.SET_NULL, null=True, verbose_name='Материал')
    manufacturer = m.ForeignKey(Manufacturer, on_delete=m.SET_NULL, null=True, verbose_name='Производитель')
    class Meta:
        managed = False
        db_table = 'bag'
        verbose_name = 'Сумка'
        verbose_name_plural = 'Сумки'
    def __str__(self):
        return self.name


class BagHasColor(m.Model):
    bag = m.ForeignKey(Bag, on_delete=m.CASCADE, verbose_name='Сумка')
    color = m.ForeignKey(Color, on_delete=m.CASCADE, verbose_name='Цвет')
    quantity = m.IntegerField('Количество', default=0)
    class Meta:
        managed = False
        db_table = 'bag_has_color'
        verbose_name = 'Цвет и количество'
        verbose_name_plural = 'Цвета и количество'
    def __str__(self):
        return f'{self.color.name} — {self.quantity} шт.'

class User(m.Model):
    name = m.CharField('Имя', max_length=45)
    surname = m.CharField('Фамилия', max_length=45, blank=True)
    email = m.EmailField('Email', unique=True)
    phone = m.CharField('Телефон', max_length=13, blank=True)
    addresses = m.CharField('Адрес', max_length=100, blank=True)
    is_active = m.BooleanField('Активен', default=True)
    is_staff = m.BooleanField('Администратор', default=False)
    date_joined = m.DateTimeField('Дата регистрации')
    class Meta:
        managed = False
        db_table = 'users'
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'
    def __str__(self):
        return f'{self.name} ({self.email})'

class Order(m.Model):
    STATUS = [
        ('new','Новый'),('confirmed','Подтверждён'),('paid','Оплачен'),
        ('processing','В обработке'),('shipped','Отправлен'),
        ('delivered','Доставлен'),('cancelled','Отменён'),('returned','Возврат'),
    ]
    date_orders = m.DateTimeField('Дата заказа')
    status = m.CharField('Статус', max_length=20, choices=STATUS, default='new')
    addresses = m.CharField('Адрес', max_length=255)
    total_price = m.DecimalField('Сумма', max_digits=10, decimal_places=2)
    users_id = m.IntegerField('ID пользователя')
    class Meta:
        managed = False
        db_table = 'orders'
        verbose_name = 'Заказ'
        verbose_name_plural = 'Заказы'
    def __str__(self):
        return f'Заказ #{self.id}'

class Review(m.Model):
    users_id = m.IntegerField('ID пользователя')
    bag_id = m.IntegerField('ID сумки')
    rating = m.DecimalField('Оценка', max_digits=2, decimal_places=1)
    comment = m.TextField('Комментарий', blank=True)
    date_created = m.DateField('Дата', auto_now_add=False)
    is_approved = m.BooleanField('Одобрен', default=False)
    class Meta:
        managed = False
        db_table = 'review'
        verbose_name = 'Отзыв'
        verbose_name_plural = 'Отзывы'
    def __str__(self):
        return f'Отзыв #{self.id} — оценка {self.rating}'

class Logging(m.Model):
    module = m.CharField('Модуль', max_length=45)
    ip = m.CharField('IP', max_length=45)
    price = m.DecimalField('Сумма', max_digits=15, decimal_places=2, null=True, blank=True)
    date_purchase = m.DateTimeField('Дата')
    users_id = m.IntegerField('ID пользователя', null=True, blank=True)
    class Meta:
        managed = False
        db_table = 'logging'
        verbose_name = 'Лог'
        verbose_name_plural = 'Логи'
    def __str__(self):
        return f'{self.module} — {self.date_purchase}'


# ─── Регистрация в админке ────────────────────────


class BagColorInline(admin.TabularInline):
    model = BagHasColor
    extra = 1
    verbose_name = 'Цвет / количество'
    verbose_name_plural = 'Цвета и количество на складе'

@admin.register(Bag)
class BagAdmin(admin.ModelAdmin):
    list_display = ('name', 'price', 'type', 'material', 'manufacturer')
    list_filter = ('type', 'material', 'manufacturer')
    search_fields = ('name',)
    inlines = [BagColorInline]

@admin.register(Type)
class TypeAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')

@admin.register(Material)
class MaterialAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')

@admin.register(Manufacturer)
class ManufacturerAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'country')

@admin.register(Color)
class ColorAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('name', 'surname', 'email', 'phone', 'is_active', 'is_staff', 'date_joined')
    list_filter = ('is_active', 'is_staff')
    search_fields = ('email', 'name')
    list_editable = ('is_active', 'is_staff')

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'users_id', 'status', 'total_price', 'date_orders', 'addresses')
    list_filter = ('status',)
    list_editable = ('status',)

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('id', 'users_id', 'bag_id', 'rating', 'comment', 'date_created', 'is_approved')
    list_filter = ('is_approved',)
    list_editable = ('is_approved',)
    actions = ['approve_all']

    def approve_all(self, request, queryset):
        queryset.update(is_approved=True)
        self.message_user(request, 'Отзывы одобрены!')
    approve_all.short_description = 'Одобрить выбранные отзывы'

@admin.register(Logging)
class LoggingAdmin(admin.ModelAdmin):
    list_display = ('module', 'ip', 'users_id', 'price', 'date_purchase')
    list_filter = ('module',)

admin.site.site_header = 'BagShop — Панель управления'
admin.site.site_title = 'BagShop Admin'
admin.site.index_title = 'Добро пожаловать'

# ─── Аналитика в Django админке ──────────────────

from django.urls import path as _path
from django.template.response import TemplateResponse
from shop import db as _db


original_get_urls = admin.site.__class__.get_urls

def get_urls_with_analytics(self):
    urls = original_get_urls(self)
    custom = [
        _path('analytics/', self.admin_view(analytics_view), name='analytics'),
    ]
    return custom + urls

def analytics_view(request):
    stats = _db.get_analytics()
    context = {
        **admin.site.each_context(request),
        'title': 'Аналитика',
        'stats': stats,
    }
    return TemplateResponse(request, 'admin/analytics.html', context)

admin.site.__class__.get_urls = get_urls_with_analytics