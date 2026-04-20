from django.contrib import admin
from .models import Book, Review


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ('title', 'authors', 'genre', 'price', 'stock_quantity', 'isbn')
    list_filter = ('genre',)
    search_fields = ('title', 'authors', 'isbn')
    ordering = ('-created_at',)
    list_editable = ('price', 'stock_quantity')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('book', 'user', 'rating', 'created_at')
    list_filter = ('rating',)
    search_fields = ('book__title', 'user__email')
    readonly_fields = ('created_at',)
