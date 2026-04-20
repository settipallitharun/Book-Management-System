from django.urls import path
from .views import OrderListView, PlaceOrderView, OrderDetailView, OrderStatusUpdateView
from .cart_views import (
    CartView, UpdateCartItemView, RemoveFromCartView, ClearCartView, ConvertCartToOrderView
)

urlpatterns = [
    # Cart
    path('cart/', CartView.as_view(), name='cart'),
    path('cart/<int:item_id>/', UpdateCartItemView.as_view(), name='cart-update-item'),
    path('cart/<int:item_id>/remove/', RemoveFromCartView.as_view(), name='cart-remove-item'),
    path('cart/clear/', ClearCartView.as_view(), name='cart-clear'),
    path('cart/checkout/', ConvertCartToOrderView.as_view(), name='cart-checkout'),
    
    # Orders
    path('orders/', OrderListView.as_view(), name='order-list'),
    path('orders/place/', PlaceOrderView.as_view(), name='order-place'),
    path('orders/<int:pk>/', OrderDetailView.as_view(), name='order-detail'),
    path('orders/<int:pk>/status/', OrderStatusUpdateView.as_view(), name='order-status-update'),
]
