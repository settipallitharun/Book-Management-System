from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from apps.users.models import User


class Book(models.Model):
    """
    Represents a book in the store.
    ISBN is unique. Price must be positive. Stock cannot be negative.
    average_rating is computed via DB annotation in views for performance;
    the model property is a fallback for single-object access.
    """
    title = models.CharField(max_length=255, db_index=True)
    authors = models.CharField(max_length=500, db_index=True)
    genre = models.CharField(max_length=100, db_index=True)
    isbn = models.CharField(max_length=20, unique=True)
    price = models.DecimalField(
        max_digits=10, decimal_places=2,
        validators=[MinValueValidator(0.01)],  # price must be > 0
    )
    description = models.TextField(blank=True)
    stock_quantity = models.PositiveIntegerField(default=0)  # PositiveIntegerField prevents negatives at DB level
    image_url = models.URLField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'books'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['title', 'authors', 'genre']),
        ]

    def __str__(self):
        return f"{self.title} by {self.authors}"

    @property
    def average_rating(self):
        """Fallback property — use DB annotation (avg_rating) in list views."""
        agg = self.reviews.aggregate(avg=models.Avg('rating'))
        avg = agg.get('avg')
        return round(avg, 2) if avg is not None else None


class Review(models.Model):
    """
    A user's rating and comment for a book.
    Each user may only submit one review per book (unique_together constraint).
    """
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='reviews')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reviews')
    rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        help_text='Star rating from 1 (worst) to 5 (best).',
    )
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'reviews'
        unique_together = ('book', 'user')
        ordering = ['-created_at']

    def __str__(self):
        return f"Review by {self.user.name} on '{self.book.title}' ({self.rating}/5)"


class Wishlist(models.Model):
    """
    Stores a user's wishlist of books.
    Each user has one wishlist, books are stored via WishlistItem.
    """
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='wishlist')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'wishlists'

    def __str__(self):
        return f"Wishlist of {self.user.name}"


class WishlistItem(models.Model):
    """
    Individual book in a user's wishlist.
    unique_together ensures a book appears only once per wishlist.
    """
    wishlist = models.ForeignKey(Wishlist, on_delete=models.CASCADE, related_name='items')
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='wishlist_items')
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'wishlist_items'
        unique_together = ('wishlist', 'book')
        ordering = ['-added_at']

    def __str__(self):
        return f"{self.book.title} in {self.wishlist.user.name}'s wishlist"
