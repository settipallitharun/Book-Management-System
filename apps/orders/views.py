import logging
from rest_framework import generics, filters
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiResponse, OpenApiExample
from .models import Order
from .serializers import OrderSerializer, PlaceOrderSerializer, OrderStatusUpdateSerializer
from .filters import OrderFilter
from apps.users.permissions import IsAdmin, IsCustomer, IsOwnerOrAdmin
from apps.utils.responses import success_response

logger = logging.getLogger('bookstore')


def _order_queryset():
    """Optimised base queryset — avoids N+1 on user and items."""
    return Order.objects.select_related('user').prefetch_related('items__book')


@extend_schema(tags=['Orders'])
class OrderListView(generics.ListAPIView):
    """
    GET — Admin only. List all orders with filtering and pagination.
    Supports filtering by order_status, payment_status, and customer_email.
    """
    serializer_class = OrderSerializer
    permission_classes = [IsAdmin]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_class = OrderFilter
    ordering_fields = ['created_at', 'total_amount']
    ordering = ['-created_at']

    def get_queryset(self):
        return _order_queryset()

    @extend_schema(
        summary='List all orders (Admin only)',
        description='Returns a paginated list of all orders. Filterable by status and customer email.',
        parameters=[
            OpenApiParameter('order_status', str, description='Filter by order status: Pending, Shipped, Delivered, Cancelled'),
            OpenApiParameter('payment_status', str, description='Filter by payment status: Pending, Paid, Failed, Refunded'),
            OpenApiParameter('customer_email', str, description='Partial match on customer email'),
            OpenApiParameter('created_after', str, description='ISO 8601 datetime — orders created after this time'),
            OpenApiParameter('created_before', str, description='ISO 8601 datetime — orders created before this time'),
            OpenApiParameter('ordering', str, description='Sort by created_at or total_amount. Prefix - for descending.'),
        ],
        responses={200: OrderSerializer(many=True), 403: OpenApiResponse(description='Admin role required')},
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


@extend_schema(tags=['Orders'])
class PlaceOrderView(APIView):
    """
    POST — Customer only. Place a new order.
    Stock is validated and decremented atomically. Mock payment is applied immediately.
    """
    permission_classes = [IsCustomer]

    @extend_schema(
        summary='Place a new order (Customer only)',
        description=(
            'Places an order for one or more books. Stock is checked and decremented '
            'atomically using SELECT FOR UPDATE to prevent race conditions. '
            'Mock payment is applied immediately (status → Paid).'
        ),
        request=PlaceOrderSerializer,
        responses={
            201: OrderSerializer,
            400: OpenApiResponse(description='Insufficient stock, invalid book ID, or duplicate items'),
            403: OpenApiResponse(description='Customer role required'),
        },
        examples=[
            OpenApiExample(
                'Place Order Example',
                value={'items': [{'book_id': 1, 'quantity': 2}, {'book_id': 3, 'quantity': 1}]},
                request_only=True,
            )
        ],
    )
    def post(self, request):
        serializer = PlaceOrderSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        order = serializer.save()
        logger.info(
            'Order placed: id=%s total=%.2f items=%d by customer %s',
            order.id, order.total_amount, order.items.count(), request.user.email,
        )
        return success_response(
            data=OrderSerializer(order).data,
            message='Order placed successfully.',
            status=201,
        )


@extend_schema(tags=['Orders'])
class OrderDetailView(generics.RetrieveAPIView):
    """
    GET — Order owner or Admin. Retrieve full order details including all items.
    """
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated, IsOwnerOrAdmin]

    def get_queryset(self):
        return _order_queryset()

    @extend_schema(
        summary='Get order details',
        description='Returns full order details. Accessible by the order owner or any admin.',
        responses={
            200: OrderSerializer,
            403: OpenApiResponse(description='Not the order owner and not an admin'),
            404: OpenApiResponse(description='Order not found'),
        },
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


@extend_schema(tags=['Orders'])
class OrderStatusUpdateView(APIView):
    """
    PUT — Admin only. Update the order_status and/or payment_status of an order.
    """
    permission_classes = [IsAdmin]

    @extend_schema(
        summary='Update order status (Admin only)',
        description='Allows an admin to update the order status (e.g. Shipped, Delivered) and payment status.',
        request=OrderStatusUpdateSerializer,
        responses={
            200: OrderSerializer,
            400: OpenApiResponse(description='Invalid status value'),
            403: OpenApiResponse(description='Admin role required'),
            404: OpenApiResponse(description='Order not found'),
        },
        examples=[
            OpenApiExample(
                'Mark as Shipped',
                value={'order_status': 'Shipped', 'payment_status': 'Paid'},
                request_only=True,
            )
        ],
    )
    def put(self, request, pk):
        order = generics.get_object_or_404(_order_queryset(), pk=pk)
        serializer = OrderStatusUpdateSerializer(order, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        logger.info(
            'Order status updated: id=%s order_status=%s payment_status=%s by admin %s',
            pk, order.order_status, order.payment_status, request.user.email,
        )
        return success_response(
            data=OrderSerializer(order).data,
            message='Order status updated.',
        )
