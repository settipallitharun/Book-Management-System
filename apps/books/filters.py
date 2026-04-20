import django_filters
from django.db.models import Avg, Count
from .models import Book


class BookFilter(django_filters.FilterSet):
    """
    Filterset for the book list endpoint.
    Supports:
    - genre: Exact match (case-insensitive)
    - author: Partial match (case-insensitive)
    - min_price, max_price: Price range filter
    - in_stock: Filter by availability
    - min_rating, max_rating: Filter by average rating (requires db annotation)
    - only_available: Quick filter for in_stock items
    
    Full-text search (title/author/genre) is handled by DRF SearchFilter.
    """
    genre = django_filters.CharFilter(field_name='genre', lookup_expr='iexact')
    author = django_filters.CharFilter(field_name='authors', lookup_expr='icontains')
    min_price = django_filters.NumberFilter(field_name='price', lookup_expr='gte')
    max_price = django_filters.NumberFilter(field_name='price', lookup_expr='lte')
    in_stock = django_filters.BooleanFilter(method='filter_in_stock')
    min_rating = django_filters.NumberFilter(method='filter_min_rating', label='Minimum rating (1-5)')
    max_rating = django_filters.NumberFilter(method='filter_max_rating', label='Maximum rating (1-5)')
    only_available = django_filters.BooleanFilter(method='filter_only_available', label='Only show available books')

    class Meta:
        model = Book
        fields = ['genre', 'author', 'min_price', 'max_price', 'in_stock', 'min_rating', 'max_rating', 'only_available']

    def filter_in_stock(self, queryset, name, value):
        """Filter books by stock availability."""
        if value is True:
            return queryset.filter(stock_quantity__gt=0)
        if value is False:
            return queryset.filter(stock_quantity=0)
        return queryset

    def filter_only_available(self, queryset, name, value):
        """Quick filter for in-stock items."""
        if value:
            return queryset.filter(stock_quantity__gt=0)
        return queryset

    def filter_min_rating(self, queryset, name, value):
        """Filter books by minimum average rating."""
        queryset = queryset.annotate(avg_rating=Avg('reviews__rating'))
        return queryset.filter(avg_rating__gte=value)

    def filter_max_rating(self, queryset, name, value):
        """Filter books by maximum average rating."""
        queryset = queryset.annotate(avg_rating=Avg('reviews__rating'))
        return queryset.filter(avg_rating__lte=value)

