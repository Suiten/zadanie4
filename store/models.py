from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
import datetime

class Category(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name="Название категории")

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Категория"
        verbose_name_plural = "Категории"

class Book(models.Model):
    title = models.CharField(max_length=200, verbose_name="Название")
    author = models.CharField(max_length=200, verbose_name="Автор")
    publication_year = models.IntegerField(verbose_name="Год написания")
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Категория")
    description = models.TextField(blank=True, verbose_name="Описание")
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Цена")
    stock_quantity = models.PositiveIntegerField(default=0, verbose_name="Количество на складе")
    is_available_for_purchase = models.BooleanField(default=True, verbose_name="Доступна для покупки")
    is_available_for_rent = models.BooleanField(default=True, verbose_name="Доступна для аренды")
    # cover_image = models.ImageField(upload_to='book_covers/', blank=True, null=True, verbose_name="Обложка") # We can add this later

    def __str__(self):
        return f"{self.title} - {self.author}"

    class Meta:
        verbose_name = "Книга"
        verbose_name_plural = "Книги"
        ordering = ['title']

class Rental(models.Model):
    RENTAL_PERIOD_CHOICES = [
        (14, "2 недели"),
        (30, "1 месяц"),
        (90, "3 месяца"),
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Пользователь")
    book = models.ForeignKey(Book, on_delete=models.CASCADE, verbose_name="Книга")
    rental_date = models.DateTimeField(default=timezone.now, verbose_name="Дата аренды")
    rental_period_days = models.IntegerField(choices=RENTAL_PERIOD_CHOICES, default=14, verbose_name="Срок аренды (дни)")
    due_date = models.DateTimeField(verbose_name="Дата возврата")
    is_active = models.BooleanField(default=True, verbose_name="Активна")

    def save(self, *args, **kwargs):
        if not self.due_date:
            self.due_date = self.rental_date + datetime.timedelta(days=self.rental_period_days)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.user.username} арендовал '{self.book.title}' до {self.due_date.strftime('%Y-%m-%d')}"

    class Meta:
        verbose_name = "Аренда"
        verbose_name_plural = "Аренды"

class Purchase(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Пользователь")
    book = models.ForeignKey(Book, on_delete=models.CASCADE, verbose_name="Книга")
    purchase_date = models.DateTimeField(default=timezone.now, verbose_name="Дата покупки")
    price_at_purchase = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Цена покупки")

    def save(self, *args, **kwargs):
        if not self.id: # Only set price_at_purchase on creation
            self.price_at_purchase = self.book.price
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.user.username} купил '{self.book.title}' за {self.price_at_purchase}"

    class Meta:
        verbose_name = "Покупка"
        verbose_name_plural = "Покупки"
