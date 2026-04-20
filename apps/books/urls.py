from django.urls import path
from .views import BookListCreateView, BookDetailView, ReviewCreateView, ReviewListView, TopRatedBooksView
from .wishlist_views import WishlistView, RemoveFromWishlistView, ClearWishlistView

urlpatterns = [
    # Books
    path('books/', BookListCreateView.as_view(), name='book-list-create'),
    path('books/<int:pk>/', BookDetailView.as_view(), name='book-detail'),
    path('books/top-rated/', TopRatedBooksView.as_view(), name='top-rated-books'),
    
    # Reviews
    path('books/<int:pk>/reviews/', ReviewListView.as_view(), name='book-reviews'),
    path('books/<int:pk>/reviews/add/', ReviewCreateView.as_view(), name='book-review-add'),
    
    # Wishlist
    path('wishlist/', WishlistView.as_view(), name='wishlist'),
    path('wishlist/<int:item_id>/', RemoveFromWishlistView.as_view(), name='wishlist-remove'),
    path('wishlist/clear/', ClearWishlistView.as_view(), name='wishlist-clear'),
]
