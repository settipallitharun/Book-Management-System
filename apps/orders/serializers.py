from rest_framework import serializers
from django.db import transaction
from .models import Order, OrderItem
from apps.books.models import Book


class OrderItemInputSerializer(serializers.Serializer):
    """Input shape for a single line item when placing an order."""
    book_id = serializers.IntegerField(min_value=1)
    quantity = serializers.IntegerField(min_value=1, max_value=999)


class OrderItemSerializer(serializers.ModelSerializer):
    """Read serializer for an order line item — includes book snapshot fields."""
    book_title = serializers.CharField(source='book.title', read_only=True)
    book_isbn = serializers.CharField(source='book.isbn', read_only=True)
    book_authors = serializers.CharField(source='book.authors', read_only=True)
    subtotal = serializers.SerializerMethodField()

    class Meta:
        model = OrderItem
        fields = ('id', 'book_id', 'book_title', 'book_isbn', 'book_authors',
                  'quantity', 'unit_price', 'subtotal')
        read_only_fields = ('id', 'unit_price')

    def get_subtotal(self, obj):
        return round(obj.unit_price * obj.quantity, 2)


class OrderSerializer(serializers.ModelSerializer):
    """Full read serializer for an order, including all line items."""
    items = OrderItemSerializer(many=True, read_only=True)
    # Always read from the stored snapshot, not the live user record
    customer_name = serializers.CharField(read_only=True)
    customer_email = serializers.CharField(read_only=True)

    class Meta:
        model = Order
        fields = (
            'id', 'customer_name', 'customer_email',
            'order_status', 'payment_status', 'total_amount',
            'items', 'created_at', 'updated_at',
        )
        read_only_fields = fields  # entire serializer is read-only


class PlaceOrderSerializer(serializers.Serializer):
    """
    Write serializer for placing a new order.
    Validates stock availability and creates the order atomically.
    """
    items = OrderItemInputSerializer(many=True, min_length=1)

    def validate_items(self, items):
        book_ids = [item['book_id'] for item in items]
        if len(book_ids) != len(set(book_ids)):
            raise serializers.ValidationError('Duplicate book IDs are not allowed in a single order.')
        return items

    @transaction.atomic
    def create(self, validated_data):
        user = self.context['request'].user
        items_data = validated_data['items']
        book_id_list = [i['book_id'] for i in items_data]

        # Lock rows to prevent concurrent stock depletion (race condition guard)
        books = {
            b.id: b
            for b in Book.objects.select_for_update().filter(id__in=book_id_list)
        }

        # ── Validate all items before touching the DB ─────────────────────────
        errors = []
        for item in items_data:
            book = books.get(item['book_id'])
            if not book:
                errors.append(f"Book with id {item['book_id']} does not exist.")
                continue
            if book.stock_quantity < item['quantity']:
                errors.append(
                    f"Insufficient stock for '{book.title}'. "
                    f"Requested: {item['quantity']}, available: {book.stock_quantity}."
                )
        if errors:
            raise serializers.ValidationError(errors)

        # ── Create order header ───────────────────────────────────────────────
        order = Order.objects.create(
            user=user,
            customer_name=user.name,
            customer_email=user.email,
        )

        # ── Create line items and deduct stock ────────────────────────────────
        total = 0
        for item in items_data:
            book = books[item['book_id']]
            qty = item['quantity']
            OrderItem.objects.create(
                order=order,
                book=book,
                quantity=qty,
                unit_price=book.price,  # snapshot price at order time
            )
            total += book.price * qty
            book.stock_quantity -= qty
            book.save(update_fields=['stock_quantity'])

        # ── Finalise order (mock payment always succeeds) ─────────────────────
        order.total_amount = total
        order.payment_status = Order.PaymentStatus.PAID
        order.save(update_fields=['total_amount', 'payment_status'])
        return order


class OrderStatusUpdateSerializer(serializers.ModelSerializer):
    """Write serializer for admin status updates — only status fields are writable."""

    class Meta:
        model = Order
        fields = ('order_status', 'payment_status')
