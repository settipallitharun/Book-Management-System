import logging
from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from drf_spectacular.utils import extend_schema, OpenApiResponse, OpenApiExample

from apps.books.models import Wishlist, WishlistItem, Book
from apps.books.wishlist_serializers import WishlistSerializer, AddToWishlistSerializer
from apps.utils.responses import success_response

logger = logging.getLogger('bookstore')


@extend_schema(tags=['Wishlist'])
class WishlistView(APIView):
    """
    GET — Get user's wishlist
    POST — Add a book to wishlist
    """
    permission_classes = [IsAuthenticated]

    @extend_schema(
        summary='Get user wishlist',
        description='Returns the authenticated user\'s wishlist with all books.',
        responses={200: WishlistSerializer}
    )
    def get(self, request):
        """Retrieve user's wishlist."""
        wishlist, created = Wishlist.objects.get_or_create(user=request.user)
        serializer = WishlistSerializer(wishlist)
        return Response(success_response(serializer.data, 'Wishlist retrieved successfully'))

    @extend_schema(
        summary='Add book to wishlist',
        description='Adds a book to the user\'s wishlist.',
        request=AddToWishlistSerializer,
        responses={
            201: OpenApiResponse(description='Book added to wishlist'),
            400: OpenApiResponse(description='Validation error'),
            404: OpenApiResponse(description='Book not found'),
        }
    )
    def post(self, request):
        """Add a book to wishlist."""
        serializer = AddToWishlistSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        book = Book.objects.get(id=serializer.validated_data['book_id'])
        wishlist, created = Wishlist.objects.get_or_create(user=request.user)

        # Check if already in wishlist
        if WishlistItem.objects.filter(wishlist=wishlist, book=book).exists():
            return Response(
                {'detail': 'Book already in wishlist'},
                status=status.HTTP_400_BAD_REQUEST
            )

        WishlistItem.objects.create(wishlist=wishlist, book=book)
        logger.info(f"User {request.user.email} added {book.title} to wishlist")

        wishlist_data = WishlistSerializer(wishlist).data
        return Response(
            success_response(wishlist_data, f'"{book.title}" added to wishlist'),
            status=status.HTTP_201_CREATED
        )


@extend_schema(tags=['Wishlist'])
class RemoveFromWishlistView(APIView):
    """DELETE — Remove a book from wishlist"""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        summary='Remove book from wishlist',
        description='Removes a book from the user\'s wishlist.',
        responses={
            200: OpenApiResponse(description='Book removed'),
            404: OpenApiResponse(description='Wishlist item not found'),
        }
    )
    def delete(self, request, item_id):
        """Remove a book from wishlist."""
        try:
            wishlist = Wishlist.objects.get(user=request.user)
            item = WishlistItem.objects.get(id=item_id, wishlist=wishlist)
            book_title = item.book.title
            item.delete()
            logger.info(f"User {request.user.email} removed {book_title} from wishlist")
            return Response(
                success_response(None, f'"{book_title}" removed from wishlist'),
                status=status.HTTP_200_OK
            )
        except (Wishlist.DoesNotExist, WishlistItem.DoesNotExist):
            return Response(
                {'detail': 'Item not found in wishlist'},
                status=status.HTTP_404_NOT_FOUND
            )


@extend_schema(tags=['Wishlist'])
class ClearWishlistView(APIView):
    """DELETE — Clear all items from wishlist"""
    permission_classes = [IsAuthenticated]

    @extend_schema(
        summary='Clear wishlist',
        description='Removes all books from the user\'s wishlist.',
        responses={200: OpenApiResponse(description='Wishlist cleared')}
    )
    def delete(self, request):
        """Clear entire wishlist."""
        try:
            wishlist = Wishlist.objects.get(user=request.user)
            count = wishlist.items.count()
            wishlist.items.all().delete()
            logger.info(f"User {request.user.email} cleared wishlist ({count} items)")
            return Response(
                success_response(None, f'Wishlist cleared ({count} items removed)'),
                status=status.HTTP_200_OK
            )
        except Wishlist.DoesNotExist:
            return Response(
                success_response(None, 'Wishlist is already empty'),
                status=status.HTTP_200_OK
            )
