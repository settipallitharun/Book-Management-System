import django_filters
from .models import Order


class OrderFilter(django_filters.FilterSet):
    """
    Filterset for the admin order list endpoint.
    Supports filtering by order status, payment status, and customer email.
    """
    order_status = django_filters.ChoiceFilter(choices=Order.OrderStatus.choices)
    payment_status = django_filters.ChoiceFilter(choices=Order.PaymentStatus.choices)
    customer_email = django_filters.CharFilter(field_name='customer_email', lookup_expr='icontains')
    # Date range filters
    created_after = django_filters.DateTimeFilter(field_name='created_at', lookup_expr='gte')
    created_before = django_filters.DateTimeFilter(field_name='created_at', lookup_expr='lte')

    class Meta:
        model = Order
        fields = ['order_status', 'payment_status', 'customer_email']
