import logging
from django.db.models import Avg, Count
from rest_framework import generics, filters
from rest_framework.permissions import IsAuthenticatedOrReadOnly, IsAuthenticated
from rest_framework.views import APIView
from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiExample, OpenApiResponse
from .models import Book, Review
from .serializers import BookSerializer, BookDetailSerializer, ReviewSerializer
from .filters import BookFilter
from apps.users.permissions import IsAdmin
from apps.utils.responses import success_response

logger = logging.getLogger('bookstore')


def _annotated_books():
    """
    Base queryset with DB-level aggregations to avoid N+1 queries.
    avg_rating and num_reviews are attached directly to each Book instance.
    """
    return (
        Book.objects
        .prefetch_related('reviews__user')
        .annotate(avg_rating=Avg('reviews__rating'), num_reviews=Count('reviews'))
    )


@extend_schema(tags=['Books'])
class BookListCreateView(generics.ListCreateAPIView):
    """
    GET  — Public. List all books with search, filter, and pagination.
    POST — Admin only. Create a new book.
    """
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = BookFilter
    search_fields = ['title', 'authors', 'genre']
    ordering_fields = ['price', 'created_at', 'title', 'stock_quantity']
    ordering = ['-created_at']

    def get_queryset(self):
        return _annotated_books()

    def get_serializer_class(self):
        return BookSerializer

    def get_permissions(self):
        if self.request.method == 'POST':
            return [IsAdmin()]
        return [IsAuthenticatedOrReadOnly()]

    @extend_schema(
        summary='List all books',
        description=(
            'Returns a paginated list of books. Supports full-text search across '
            'title, author, and genre. Filter by genre, price range, stock status, '
            'or author name. Sort by price, title, or date added.'
        ),
        parameters=[
            OpenApiParameter('search', str, description='Search title, author, or genre'),
            OpenApiParameter('genre', str, description='Exact genre match (case-insensitive)'),
            OpenApiParameter('author', str, description='Partial author name match'),
            OpenApiParameter('min_price', float, description='Minimum price (inclusive)'),
            OpenApiParameter('max_price', float, description='Maximum price (inclusive)'),
            OpenApiParameter('in_stock', bool, description='true = only in-stock books'),
            OpenApiParameter('ordering', str, description='Sort field. Prefix with - for descending. E.g. -price'),
            OpenApiParameter('page', int, description='Page number'),
            OpenApiParameter('page_size', int, description='Results per page (max 100)'),
        ],
        responses={200: BookSerializer(many=True)},
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    @extend_schema(
        summary='Create a new book (Admin only)',
        description='Creates a book record. ISBN must be unique. Price must be positive.',
        request=BookSerializer,
        responses={
            201: BookSerializer,
            400: OpenApiResponse(description='Validation error (duplicate ISBN, invalid price, etc.)'),
            403: OpenApiResponse(description='Admin role required'),
        },
        examples=[
            OpenApiExample(
                'Create Book Example',
                value={
                    'title': 'Clean Code',
                    'authors': 'Robert C. Martin',
                    'genre': 'Technology',
                    'isbn': '9780132350884',
                    'price': '35.99',
                    'description': 'A handbook of agile software craftsmanship.',
                    'stock_quantity': 50,
                    'image_url': 'https://example.com/clean-code.jpg',
                },
                request_only=True,
            )
        ],
    )
    def post(self, request, *args, **kwargs):
        response = super().post(request, *args, **kwargs)
        if response.status_code == 201:
            logger.info('Book created: "%s" (ISBN: %s) by admin %s',
                        response.data.get('title'), response.data.get('isbn'), request.user.email)
        return response


@extend_schema(tags=['Books'])
class BookDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    GET    — Public. Retrieve full book details including all reviews.
    PUT    — Admin only. Full update.
    PATCH  — Admin only. Partial update.
    DELETE — Admin only. Remove book.
    """

    def get_queryset(self):
        return _annotated_books()

    def get_serializer_class(self):
        return BookDetailSerializer if self.request.method == 'GET' else BookSerializer

    def get_permissions(self):
        if self.request.method in ('PUT', 'PATCH', 'DELETE'):
            return [IsAdmin()]
        return [IsAuthenticatedOrReadOnly()]

    @extend_schema(
        summary='Get book details',
        description='Returns full book details including all reviews and average rating.',
        responses={200: BookDetailSerializer, 404: OpenApiResponse(description='Book not found')},
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    @extend_schema(
        summary='Full update a book (Admin only)',
        request=BookSerializer,
        responses={200: BookSerializer, 400: OpenApiResponse(description='Validation error')},
    )
    def put(self, request, *args, **kwargs):
        response = super().put(request, *args, **kwargs)
        if response.status_code == 200:
            logger.info('Book updated (full): id=%s by admin %s', kwargs.get('pk'), request.user.email)
        return response

    @extend_schema(
        summary='Partial update a book (Admin only)',
        request=BookSerializer,
        responses={200: BookSerializer},
    )
    def patch(self, request, *args, **kwargs):
        response = super().patch(request, *args, **kwargs)
        if response.status_code == 200:
            logger.info('Book updated (partial): id=%s by admin %s', kwargs.get('pk'), request.user.email)
        return response

    @extend_schema(
        summary='Delete a book (Admin only)',
        responses={204: OpenApiResponse(description='Deleted'), 404: OpenApiResponse(description='Not found')},
    )
    def delete(self, request, *args, **kwargs):
        book_id = kwargs.get('pk')
        response = super().delete(request, *args, **kwargs)
        if response.status_code == 204:
            logger.info('Book deleted: id=%s by admin %s', book_id, request.user.email)
        return response


@extend_schema(tags=['Reviews'])
class ReviewCreateView(APIView):
    """
    POST — Authenticated users only. Add a rating + comment for a book.
    One review per user per book is enforced.
    """
    permission_classes = [IsAuthenticated]

    @extend_schema(
        summary='Add a review for a book',
        description=(
            'Submit a star rating (1–5) and optional comment for a book. '
            'Each user may only review a given book once.'
        ),
        request=ReviewSerializer,
        responses={
            201: ReviewSerializer,
            400: OpenApiResponse(description='Already reviewed or invalid rating'),
            401: OpenApiResponse(description='Authentication required'),
        },
        examples=[
            OpenApiExample(
                'Review Example',
                value={'rating': 5, 'comment': 'Absolutely fantastic book!'},
                request_only=True,
            )
        ],
    )
    def post(self, request, pk):
        book = generics.get_object_or_404(Book, pk=pk)
        serializer = ReviewSerializer(
            data=request.data,
            context={'request': request, 'book': book},
        )
        serializer.is_valid(raise_exception=True)
        review = serializer.save()
        logger.info('Review added: book_id=%s rating=%s by user %s', pk, review.rating, request.user.email)
        return success_response(
            data=ReviewSerializer(review, context={'request': request}).data,
            message='Review added successfully.',
            status=201,
        )


@extend_schema(tags=['Reviews'])
class ReviewListView(generics.ListAPIView):
    """GET — Public. List all reviews for a specific book."""
    serializer_class = ReviewSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

    @extend_schema(
        summary='List reviews for a book',
        description='Returns all reviews for the given book, ordered by most recent first.',
        parameters=[
            OpenApiParameter('page', int, description='Page number'),
            OpenApiParameter('page_size', int, description='Results per page'),
        ],
    )
    def get_queryset(self):
        # Confirm the book exists before listing its reviews
        generics.get_object_or_404(Book, pk=self.kwargs['pk'])
        return Review.objects.filter(book_id=self.kwargs['pk']).select_related('user')


@extend_schema(tags=['Books'])
class TopRatedBooksView(generics.ListAPIView):
    """
    GET — Public. List top-rated books with a minimum number of reviews.
    Allows filtering by minimum rating and minimum review count.
    """
    serializer_class = BookSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    ordering = ['-avg_rating']

    def get_queryset(self):
        """Return books sorted by average rating."""
        queryset = (
            Book.objects
            .prefetch_related('reviews__user')
            .annotate(avg_rating=Avg('reviews__rating'), num_reviews=Count('reviews'))
            .filter(num_reviews__gte=1)  # Only books with at least 1 review
            .order_by('-avg_rating')
        )
        
        # Optional filters from query params
        min_rating = self.request.query_params.get('min_rating')
        min_reviews = self.request.query_params.get('min_reviews', 1)

        if min_rating:
            queryset = queryset.filter(avg_rating__gte=float(min_rating))
        if min_reviews:
            queryset = queryset.filter(num_reviews__gte=int(min_reviews))

        return queryset

    @extend_schema(
        summary='Get top-rated books',
        description='Returns books sorted by average rating (highest first). Only includes books with reviews.',
        parameters=[
            OpenApiParameter('min_rating', float, description='Minimum average rating (1-5)'),
            OpenApiParameter('min_reviews', int, description='Minimum number of reviews required'),
            OpenApiParameter('page', int, description='Page number'),
            OpenApiParameter('page_size', int, description='Results per page (max 100)'),
        ],
        responses={200: BookSerializer(many=True)},
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)
