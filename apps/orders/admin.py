from django.contrib import admin
from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('unit_price', 'subtotal')


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'customer_email', 'order_status', 'payment_status', 'total_amount', 'created_at')
    list_filter = ('order_status', 'payment_status')
    search_fields = ('customer_email', 'customer_name')
    ordering = ('-created_at',)
    readonly_fields = ('total_amount', 'customer_name', 'customer_email', 'created_at', 'updated_at')
    inlines = [OrderItemInline]
    list_editable = ('order_status', 'payment_status')
