from django.contrib import admin
from .models import Category, Book, Rental, Purchase

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)

@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'category', 'price', 'stock_quantity', 'is_available_for_purchase', 'is_available_for_rent')
    list_filter = ('category', 'is_available_for_purchase', 'is_available_for_rent', 'publication_year')
    search_fields = ('title', 'author', 'description')
    list_editable = ('price', 'stock_quantity', 'is_available_for_purchase', 'is_available_for_rent')
    fieldsets = (
        (None, {
            'fields': ('title', 'author', 'description')
        }),
        ('Details', {
            'fields': ('category', 'publication_year', 'price', 'stock_quantity')
        }),
        ('Availability', {
            'fields': ('is_available_for_purchase', 'is_available_for_rent')
        }),
        # ('Cover Image', { # Uncomment if/when cover_image is added to model
        #     'fields': ('cover_image',)
        # })
    )

@admin.register(Rental)
class RentalAdmin(admin.ModelAdmin):
    list_display = ('user', 'book', 'rental_date', 'due_date', 'rental_period_days', 'is_active')
    list_filter = ('is_active', 'rental_date', 'due_date')
    search_fields = ('user__username', 'book__title')
    autocomplete_fields = ('user', 'book') # Makes selecting user/book easier

@admin.register(Purchase)
class PurchaseAdmin(admin.ModelAdmin):
    list_display = ('user', 'book', 'purchase_date', 'price_at_purchase')
    list_filter = ('purchase_date',)
    search_fields = ('user__username', 'book__title')
    autocomplete_fields = ('user', 'book')
    readonly_fields = ('price_at_purchase',)
