import pytest
from django.urls import reverse
from rest_framework.test import APIClient
from apps.users.models import User
from apps.books.models import Book, Review


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def admin_user(db):
    return User.objects.create_superuser(
        email='admin@test.com', name='Admin', password='AdminPass123!'
    )


@pytest.fixture
def customer(db):
    return User.objects.create_user(
        email='customer@test.com', name='Customer', password='TestPass123!'
    )


@pytest.fixture
def sample_book(db):
    return Book.objects.create(
        title='Clean Code', authors='Robert C. Martin', genre='Technology',
        isbn='9780132350884', price='35.99', stock_quantity=10,
    )


def _auth_client(api_client, user, password):
    """Helper: log in and attach the Bearer token to the client."""
    response = api_client.post(reverse('login'), {'email': user.email, 'password': password})
    token = response.data['access']
    api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
    return api_client


@pytest.mark.django_db
class TestBookCRUD:
    def test_list_books_unauthenticated(self, api_client, sample_book):
        """Book list is publicly accessible."""
        response = api_client.get(reverse('book-list-create'))
        assert response.status_code == 200
        assert response.data['success'] is True
        assert response.data['data']['count'] >= 1

    def test_create_book_as_admin(self, api_client, admin_user):
        """Admin can create a book."""
        client = _auth_client(api_client, admin_user, 'AdminPass123!')
        data = {
            'title': 'The Pragmatic Programmer', 'authors': 'David Thomas',
            'genre': 'Technology', 'isbn': '9780135957059',
            'price': '45.00', 'stock_quantity': 5,
        }
        response = client.post(reverse('book-list-create'), data)
        assert response.status_code == 201
        assert response.data['title'] == 'The Pragmatic Programmer'

    def test_create_book_as_customer_forbidden(self, api_client, customer):
        """Customer cannot create a book."""
        client = _auth_client(api_client, customer, 'TestPass123!')
        data = {
            'title': 'Forbidden', 'authors': 'X', 'genre': 'Fiction',
            'isbn': '1234567890001', 'price': '10.00', 'stock_quantity': 1,
        }
        response = client.post(reverse('book-list-create'), data)
        assert response.status_code == 403

    def test_create_book_duplicate_isbn_rejected(self, api_client, admin_user, sample_book):
        """Duplicate ISBN returns 400."""
        client = _auth_client(api_client, admin_user, 'AdminPass123!')
        data = {
            'title': 'Another Book', 'authors': 'Y', 'genre': 'Fiction',
            'isbn': sample_book.isbn,  # duplicate
            'price': '20.00', 'stock_quantity': 1,
        }
        response = client.post(reverse('book-list-create'), data)
        assert response.status_code == 400

    def test_create_book_negative_price_rejected(self, api_client, admin_user):
        """Negative price returns 400."""
        client = _auth_client(api_client, admin_user, 'AdminPass123!')
        data = {
            'title': 'Bad Price', 'authors': 'Z', 'genre': 'Fiction',
            'isbn': '0000000000001', 'price': '-5.00', 'stock_quantity': 1,
        }
        response = client.post(reverse('book-list-create'), data)
        assert response.status_code == 400

    def test_get_book_detail_includes_reviews(self, api_client, sample_book):
        """Book detail endpoint includes reviews list."""
        response = api_client.get(reverse('book-detail', args=[sample_book.id]))
        assert response.status_code == 200
        assert 'reviews' in response.data
        assert response.data['title'] == sample_book.title

    def test_partial_update_book_as_admin(self, api_client, admin_user, sample_book):
        """Admin can partially update a book."""
        client = _auth_client(api_client, admin_user, 'AdminPass123!')
        response = client.patch(reverse('book-detail', args=[sample_book.id]), {'price': '29.99'})
        assert response.status_code == 200
        assert str(response.data['price']) == '29.99'

    def test_full_update_book_as_admin(self, api_client, admin_user, sample_book):
        """Admin can fully update a book."""
        client = _auth_client(api_client, admin_user, 'AdminPass123!')
        data = {
            'title': 'Clean Code v2', 'authors': 'Robert C. Martin',
            'genre': 'Technology', 'isbn': sample_book.isbn,
            'price': '39.99', 'stock_quantity': 20,
        }
        response = client.put(reverse('book-detail', args=[sample_book.id]), data)
        assert response.status_code == 200
        assert response.data['title'] == 'Clean Code v2'

    def test_delete_book_as_admin(self, api_client, admin_user, sample_book):
        """Admin can delete a book."""
        client = _auth_client(api_client, admin_user, 'AdminPass123!')
        response = client.delete(reverse('book-detail', args=[sample_book.id]))
        assert response.status_code == 204

    def test_delete_book_as_customer_forbidden(self, api_client, customer, sample_book):
        """Customer cannot delete a book."""
        client = _auth_client(api_client, customer, 'TestPass123!')
        response = client.delete(reverse('book-detail', args=[sample_book.id]))
        assert response.status_code == 403

    def test_get_nonexistent_book_returns_404(self, api_client):
        """Requesting a non-existent book returns 404."""
        response = api_client.get(reverse('book-detail', args=[99999]))
        assert response.status_code == 404


@pytest.mark.django_db
class TestBookSearch:
    def test_search_by_title(self, api_client, sample_book):
        response = api_client.get(reverse('book-list-create'), {'search': 'Clean'})
        assert response.status_code == 200
        assert response.data['data']['count'] >= 1

    def test_search_by_author(self, api_client, sample_book):
        response = api_client.get(reverse('book-list-create'), {'search': 'Martin'})
        assert response.status_code == 200
        assert response.data['data']['count'] >= 1

    def test_filter_by_genre(self, api_client, sample_book):
        response = api_client.get(reverse('book-list-create'), {'genre': 'Technology'})
        assert response.status_code == 200
        assert response.data['data']['count'] >= 1

    def test_filter_by_genre_no_match(self, api_client, sample_book):
        response = api_client.get(reverse('book-list-create'), {'genre': 'NonExistentGenre'})
        assert response.status_code == 200
        assert response.data['data']['count'] == 0

    def test_filter_by_price_range(self, api_client, sample_book):
        response = api_client.get(reverse('book-list-create'), {'min_price': '30', 'max_price': '40'})
        assert response.status_code == 200
        assert response.data['data']['count'] >= 1

    def test_filter_in_stock(self, api_client, sample_book):
        response = api_client.get(reverse('book-list-create'), {'in_stock': 'true'})
        assert response.status_code == 200
        assert response.data['data']['count'] >= 1

    def test_pagination_page_size(self, api_client, sample_book):
        response = api_client.get(reverse('book-list-create'), {'page_size': '5'})
        assert response.status_code == 200
        assert 'total_pages' in response.data['data']


@pytest.mark.django_db
class TestBookReviews:
    def test_add_review_success(self, api_client, customer, sample_book):
        """Authenticated user can add a review."""
        client = _auth_client(api_client, customer, 'TestPass123!')
        response = client.post(
            reverse('book-review-add', args=[sample_book.id]),
            {'rating': 5, 'comment': 'Excellent!'},
        )
        assert response.status_code == 201
        assert response.data['success'] is True
        assert response.data['data']['rating'] == 5

    def test_duplicate_review_rejected(self, api_client, customer, sample_book):
        """Second review from same user is rejected."""
        client = _auth_client(api_client, customer, 'TestPass123!')
        client.post(reverse('book-review-add', args=[sample_book.id]), {'rating': 4, 'comment': 'Good'})
        response = client.post(reverse('book-review-add', args=[sample_book.id]), {'rating': 3, 'comment': 'Again'})
        assert response.status_code == 400

    def test_invalid_rating_rejected(self, api_client, customer, sample_book):
        """Rating outside 1–5 is rejected."""
        client = _auth_client(api_client, customer, 'TestPass123!')
        response = client.post(
            reverse('book-review-add', args=[sample_book.id]),
            {'rating': 6, 'comment': 'Too high'},
        )
        assert response.status_code == 400

    def test_unauthenticated_review_rejected(self, api_client, sample_book):
        """Unauthenticated user cannot add a review."""
        response = api_client.post(
            reverse('book-review-add', args=[sample_book.id]),
            {'rating': 3, 'comment': 'No auth'},
        )
        assert response.status_code == 401

    def test_average_rating_calculated(self, api_client, customer, admin_user, sample_book):
        """Average rating is correctly computed after reviews are added."""
        # Customer reviews
        c1 = _auth_client(APIClient(), customer, 'TestPass123!')
        c1.post(reverse('book-review-add', args=[sample_book.id]), {'rating': 4, 'comment': 'Good'})
        # Second customer
        customer2 = User.objects.create_user(email='c2@test.com', name='C2', password='TestPass123!')
        c2 = _auth_client(APIClient(), customer2, 'TestPass123!')
        c2.post(reverse('book-review-add', args=[sample_book.id]), {'rating': 2, 'comment': 'Meh'})

        response = api_client.get(reverse('book-detail', args=[sample_book.id]))
        assert response.status_code == 200
        assert response.data['average_rating'] == 3.0

    def test_list_reviews_for_book(self, api_client, customer, sample_book):
        """Review list endpoint returns reviews for the book."""
        Review.objects.create(book=sample_book, user=customer, rating=5, comment='Great')
        response = api_client.get(reverse('book-reviews', args=[sample_book.id]))
        assert response.status_code == 200
        assert response.data['data']['count'] >= 1
