import logging
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from drf_spectacular.utils import extend_schema, OpenApiResponse, OpenApiExample
from decimal import Decimal

from apps.books.models import Book
from apps.orders.models import Cart, CartItem, Order, OrderItem
from apps.orders.cart_serializers import (
    CartSerializer, AddToCartSerializer, UpdateCartItemSerializer, ConvertCartToOrderSerializer
)
from apps.utils.responses import success_response
from apps.utils.notification_service import NotificationService

logger = logging.getLogger('bookstore')


@extend_schema(tags=['Cart'])
class CartView(APIView):
    """
    GET — Get user's shopping cart
    POST — Add item to cart
    """
    permission_classes = [IsAuthenticated]

    @extend_schema(
        summary='Get shopping cart',
        description='Returns the authenticated user\'s shopping cart with all items.',
        responses={200: CartSerializer}
    )
    def get(self, request):
        """Retrieve user's cart."""
        cart, created = Cart.objects.get_or_create(user=request.user)
        # Prefetch related data to avoid N+1 queries
        cart = Cart.objects.prefetch_related('items__book').get(id=cart.id)
        serializer = CartSerializer(cart)
        return Response(success_response(serializer.data, 'Cart retrieved successfully'))

    @extend_schema(
        summary='Add item to cart',
        description='Adds a book to the user\'s shopping cart or updates quantity if already present.',
        request=AddToCartSerializer,
        responses={
            201: OpenApiResponse(description='Item added to cart'),
            400: OpenApiResponse(description='Validation error'),
        }
    )
    def post(self, request):
        """Add item to cart."""
        serializer = AddToCartSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        book = Book.objects.get(id=serializer.validated_data['book_id'])
        quantity = serializer.validated_data['quantity']
        cart, created = Cart.objects.get_or_create(user=request.user)

        # Check if book already in cart
        cart_item, item_created = CartItem.objects.get_or_create(
            cart=cart,
            book=book,
            defaults={'quantity': quantity}
        )

        if not item_created:
            # Update quantity if already in cart
            cart_item.quantity += quantity
            cart_item.save()
            action = 'quantity updated'
        else:
            action = 'added'

        logger.info(f"User {request.user.email} {action} {book.title} to cart (qty: {cart_item.quantity})")

        cart = Cart.objects.prefetch_related('items__book').get(id=cart.id)
        cart_data = CartSerializer(cart).data
        return Response(
            success_response(cart_data, f'"{book.title}" {action} to cart'),
            status=status.HTTP_201_CREATED
        )


@extend_schema(tags=['Cart'])
class UpdateCartItemView(APIView):
    """PATCH — Update cart item quantity"""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        summary='Update cart item quantity',
        description='Updates the quantity of an item in the cart.',
        request=UpdateCartItemSerializer,
        responses={
            200: CartSerializer,
            404: OpenApiResponse(description='Item not found'),
        }
    )
    def patch(self, request, item_id):
        """Update cart item quantity."""
        serializer = UpdateCartItemSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            cart = Cart.objects.get(user=request.user)
            item = CartItem.objects.get(id=item_id, cart=cart)
            item.quantity = serializer.validated_data['quantity']
            item.save()
            logger.info(f"User {request.user.email} updated {item.book.title} quantity to {item.quantity}")
            
            cart = Cart.objects.prefetch_related('items__book').get(id=cart.id)
            return Response(
                success_response(CartSerializer(cart).data, 'Cart item updated'),
                status=status.HTTP_200_OK
            )
        except (Cart.DoesNotExist, CartItem.DoesNotExist):
            return Response(
                {'detail': 'Item not found in cart'},
                status=status.HTTP_404_NOT_FOUND
            )


@extend_schema(tags=['Cart'])
class RemoveFromCartView(APIView):
    """DELETE — Remove item from cart"""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        summary='Remove item from cart',
        description='Removes a book from the user\'s shopping cart.',
        responses={
            200: CartSerializer,
            404: OpenApiResponse(description='Item not found'),
        }
    )
    def delete(self, request, item_id):
        """Remove item from cart."""
        try:
            cart = Cart.objects.get(user=request.user)
            item = CartItem.objects.get(id=item_id, cart=cart)
            book_title = item.book.title
            item.delete()
            logger.info(f"User {request.user.email} removed {book_title} from cart")
            
            cart = Cart.objects.prefetch_related('items__book').get(id=cart.id)
            return Response(
                success_response(CartSerializer(cart).data, f'"{book_title}" removed from cart'),
                status=status.HTTP_200_OK
            )
        except (Cart.DoesNotExist, CartItem.DoesNotExist):
            return Response(
                {'detail': 'Item not found in cart'},
                status=status.HTTP_404_NOT_FOUND
            )


@extend_schema(tags=['Cart'])
class ClearCartView(APIView):
    """DELETE — Clear all items from cart"""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        summary='Clear shopping cart',
        description='Removes all items from the user\'s shopping cart.',
        responses={200: OpenApiResponse(description='Cart cleared')}
    )
    def delete(self, request):
        """Clear entire cart."""
        try:
            cart = Cart.objects.get(user=request.user)
            count = cart.items.count()
            cart.items.all().delete()
            logger.info(f"User {request.user.email} cleared cart ({count} items)")
            return Response(
                success_response(None, f'Cart cleared ({count} items removed)'),
                status=status.HTTP_200_OK
            )
        except Cart.DoesNotExist:
            return Response(
                success_response(None, 'Cart is already empty'),
                status=status.HTTP_200_OK
            )


@extend_schema(tags=['Cart'])
class ConvertCartToOrderView(APIView):
    """POST — Convert cart to order (checkout)"""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        summary='Checkout - Convert cart to order',
        description='Converts the shopping cart to an order. Validates stock, decrements inventory, and processes payment.',
        request=ConvertCartToOrderSerializer,
        responses={
            201: OpenApiResponse(description='Order created successfully'),
            400: OpenApiResponse(description='Validation error or insufficient stock'),
            409: OpenApiResponse(description='Cart is empty'),
        }
    )
    def post(self, request):
        """Convert cart to order."""
        try:
            cart = Cart.objects.get(user=request.user)
        except Cart.DoesNotExist:
            return Response(
                {'detail': 'Cart not found'},
                status=status.HTTP_404_NOT_FOUND
            )

        if not cart.items.exists():
            return Response(
                {'detail': 'Cannot checkout with an empty cart'},
                status=status.HTTP_409_CONFLICT
            )

        # Validate stock for all items
        for cart_item in cart.items.all():
            if cart_item.quantity > cart_item.book.stock_quantity:
                notification = NotificationService.insufficient_stock(
                    cart_item.book, cart_item.quantity, cart_item.book.stock_quantity
                )
                return Response(
                    {'detail': notification['message']},
                    status=status.HTTP_400_BAD_REQUEST
                )

        # Create order
        total_amount = cart.get_total()
        order = Order.objects.create(
            user=request.user,
            customer_name=request.user.name,
            customer_email=request.user.email,
            total_amount=total_amount,
            payment_status=Order.PaymentStatus.PAID,  # Mock payment
            order_status=Order.OrderStatus.PENDING,
        )

        # Create order items and decrement stock
        for cart_item in cart.items.all():
            OrderItem.objects.create(
                order=order,
                book=cart_item.book,
                quantity=cart_item.quantity,
                unit_price=cart_item.book.price,
            )
            # Decrement stock
            cart_item.book.stock_quantity -= cart_item.quantity
            cart_item.book.save()

        # Clear cart
        cart.items.all().delete()

        # Send notification
        notification = NotificationService.order_placed(order)
        payment_notification = NotificationService.order_payment_received(order)

        logger.info(f"Order {order.order_id} created from cart for user {request.user.email}")

        from apps.orders.serializers import OrderSerializer
        order_data = OrderSerializer(order).data

        return Response(
            success_response({
                'order': order_data,
                'notification': notification,
                'payment_notification': payment_notification,
                'invoice': NotificationService.generate_invoice(order),
            }, 'Order placed successfully'),
            status=status.HTTP_201_CREATED
        )
