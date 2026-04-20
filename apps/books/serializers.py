from rest_framework import serializers
from django.core.validators import MinValueValidator
from .models import Book, Review
from apps.users.serializers import UserSerializer


class ReviewSerializer(serializers.ModelSerializer):
    """Serializer for reading and writing book reviews."""
    user = UserSerializer(read_only=True)

    class Meta:
        model = Review
        fields = ('id', 'user', 'rating', 'comment', 'created_at')
        read_only_fields = ('id', 'user', 'created_at')

    def validate_rating(self, value):
        if not (1 <= value <= 5):
            raise serializers.ValidationError('Rating must be between 1 and 5.')
        return value

    def validate(self, attrs):
        request = self.context['request']
        book = self.context['book']
        if Review.objects.filter(book=book, user=request.user).exists():
            raise serializers.ValidationError('You have already reviewed this book.')
        return attrs

    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user
        validated_data['book'] = self.context['book']
        return super().create(validated_data)


class BookSerializer(serializers.ModelSerializer):
    """
    Serializer for book list and create/update operations.
    average_rating and review_count are computed from DB annotations
    when available (set by the view's queryset), falling back to
    Python-level calculation — avoids N+1 on list views.
    """
    average_rating = serializers.SerializerMethodField(
        help_text='Average star rating (1–5) across all reviews, or null if no reviews.'
    )
    review_count = serializers.SerializerMethodField(
        help_text='Total number of reviews for this book.'
    )
    in_stock = serializers.SerializerMethodField(
        help_text='True when stock_quantity > 0.'
    )

    class Meta:
        model = Book
        fields = (
            'id', 'title', 'authors', 'genre', 'isbn', 'price',
            'description', 'stock_quantity', 'in_stock', 'image_url',
            'average_rating', 'review_count', 'created_at', 'updated_at',
        )
        read_only_fields = ('id', 'created_at', 'updated_at')

    # ── Validation ────────────────────────────────────────────────────────────

    def validate_price(self, value):
        if value <= 0:
            raise serializers.ValidationError('Price must be a positive number.')
        return value

    def validate_stock_quantity(self, value):
        if value < 0:
            raise serializers.ValidationError('Stock quantity cannot be negative.')
        return value

    def validate_isbn(self, value):
        # On update, exclude the current instance from the uniqueness check
        qs = Book.objects.filter(isbn=value)
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError('A book with this ISBN already exists.')
        return value

    # ── Computed fields ───────────────────────────────────────────────────────

    def get_average_rating(self, obj):
        # Use DB annotation if present (set by annotated queryset in view)
        if hasattr(obj, 'avg_rating'):
            return round(obj.avg_rating, 2) if obj.avg_rating is not None else None
        return obj.average_rating  # fallback to model property

    def get_review_count(self, obj):
        if hasattr(obj, 'num_reviews'):
            return obj.num_reviews
        return obj.reviews.count()

    def get_in_stock(self, obj):
        return obj.stock_quantity > 0


class BookDetailSerializer(BookSerializer):
    """Extended serializer that includes the full review list."""
    reviews = ReviewSerializer(many=True, read_only=True)

    class Meta(BookSerializer.Meta):
        fields = BookSerializer.Meta.fields + ('reviews',)
