from rest_framework import serializers
from apps.books.models import Book, Wishlist, WishlistItem


class WishlistItemSerializer(serializers.ModelSerializer):
    """Serializer for wishlist items — shows book details."""
    book = serializers.SerializerMethodField()

    class Meta:
        model = WishlistItem
        fields = ('id', 'book', 'added_at')
        read_only_fields = ('id', 'added_at')

    def get_book(self, obj):
        """Return book details including price and availability."""
        from .serializers import BookSerializer
        return BookSerializer(obj.book).data


class WishlistSerializer(serializers.ModelSerializer):
    """Serializer for user's wishlist."""
    items = WishlistItemSerializer(many=True, read_only=True)
    item_count = serializers.SerializerMethodField()

    class Meta:
        model = Wishlist
        fields = ('id', 'item_count', 'items', 'created_at', 'updated_at')
        read_only_fields = ('id', 'created_at', 'updated_at')

    def get_item_count(self, obj):
        """Return total items in wishlist."""
        return obj.items.count()


class AddToWishlistSerializer(serializers.Serializer):
    """Serializer for adding a book to wishlist."""
    book_id = serializers.IntegerField()

    def validate_book_id(self, value):
        """Validate that book exists."""
        try:
            Book.objects.get(id=value)
        except Book.DoesNotExist:
            raise serializers.ValidationError("Book not found.")
        return value
