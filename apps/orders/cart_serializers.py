from rest_framework import serializers
from apps.orders.models import Cart, CartItem
from apps.books.models import Book


class CartItemSerializer(serializers.ModelSerializer):
    """Serializer for individual cart items."""
    book_title = serializers.CharField(source='book.title', read_only=True)
    book_price = serializers.DecimalField(source='book.price', max_digits=10, decimal_places=2, read_only=True)
    subtotal = serializers.SerializerMethodField()

    class Meta:
        model = CartItem
        fields = ('id', 'book', 'book_title', 'book_price', 'quantity', 'subtotal', 'added_at')
        read_only_fields = ('id', 'added_at')

    def get_subtotal(self, obj):
        """Calculate line subtotal."""
        return obj.subtotal


class CartSerializer(serializers.ModelSerializer):
    """Serializer for user's shopping cart."""
    items = CartItemSerializer(many=True, read_only=True)
    total_amount = serializers.SerializerMethodField()
    item_count = serializers.SerializerMethodField()

    class Meta:
        model = Cart
        fields = ('id', 'item_count', 'total_amount', 'items', 'created_at', 'updated_at')
        read_only_fields = ('id', 'created_at', 'updated_at')

    def get_total_amount(self, obj):
        """Calculate total cart amount."""
        return obj.get_total()

    def get_item_count(self, obj):
        """Return total items in cart."""
        return obj.items.count()


class AddToCartSerializer(serializers.Serializer):
    """Serializer for adding items to cart."""
    book_id = serializers.IntegerField()
    quantity = serializers.IntegerField(min_value=1, max_value=100, default=1)

    def validate_book_id(self, value):
        """Validate that book exists and is in stock."""
        try:
            book = Book.objects.get(id=value)
            if book.stock_quantity <= 0:
                raise serializers.ValidationError("Book is out of stock.")
        except Book.DoesNotExist:
            raise serializers.ValidationError("Book not found.")
        return value

    def validate(self, attrs):
        """Validate quantity doesn't exceed stock."""
        try:
            book = Book.objects.get(id=attrs['book_id'])
            if attrs['quantity'] > book.stock_quantity:
                raise serializers.ValidationError({
                    'quantity': f"Only {book.stock_quantity} units available."
                })
        except Book.DoesNotExist:
            pass
        return attrs


class UpdateCartItemSerializer(serializers.Serializer):
    """Serializer for updating cart item quantity."""
    quantity = serializers.IntegerField(min_value=1, max_value=100)


class ConvertCartToOrderSerializer(serializers.Serializer):
    """Serializer for converting cart to order."""
    pass  # No special validation needed
