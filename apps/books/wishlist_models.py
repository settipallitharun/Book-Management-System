from django.db import models
from apps.users.models import User
from .models import Book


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
