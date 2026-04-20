import pytest
from django.urls import reverse
from rest_framework.test import APIClient
from apps.users.models import User
from apps.books.models import Book
from apps.orders.models import Order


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
def book(db):
    return Book.objects.create(
        title='Test Book', authors='Author', genre='Fiction',
        isbn='9999999999999', price='20.00', stock_quantity=10,
    )


@pytest.fixture
def book2(db):
    return Book.objects.create(
        title='Second Book', authors='Author B', genre='Science',
        isbn='8888888888888', price='15.00', stock_quantity=5,
    )


def _auth_client(api_client, user, password):
    response = api_client.post(reverse('login'), {'email': user.email, 'password': password})
    token = response.data['access']
    api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
    return api_client


@pytest.mark.django_db
class TestPlaceOrder:
    def test_place_order_success(self, api_client, customer, book):
        """Customer can place an order; total is calculated correctly."""
        client = _auth_client(api_client, customer, 'TestPass123!')
        response = client.post(
            reverse('order-place'),
            {'items': [{'book_id': book.id, 'quantity': 2}]},
            format='json',
        )
        assert response.status_code == 201
        assert response.data['success'] is True
        assert response.data['data']['total_amount'] == '40.00'
        assert response.data['data']['payment_status'] == 'Paid'

    def test_place_order_multiple_books(self, api_client, customer, book, book2):
        """Order with multiple books calculates combined total."""
        client = _auth_client(api_client, customer, 'TestPass123!')
        response = client.post(
            reverse('order-place'),
            {'items': [{'book_id': book.id, 'quantity': 1}, {'book_id': book2.id, 'quantity': 2}]},
            format='json',
        )
        assert response.status_code == 201
        # 20.00 + (2 * 15.00) = 50.00
        assert response.data['data']['total_amount'] == '50.00'

    def test_place_order_reduces_stock(self, api_client, customer, book):
        """Stock is decremented after a successful order."""
        client = _auth_client(api_client, customer, 'TestPass123!')
        client.post(
            reverse('order-place'),
            {'items': [{'book_id': book.id, 'quantity': 3}]},
            format='json',
        )
        book.refresh_from_db()
        assert book.stock_quantity == 7

    def test_place_order_insufficient_stock_returns_400(self, api_client, customer, book):
        """Ordering more than available stock returns 400 with a clear message."""
        client = _auth_client(api_client, customer, 'TestPass123!')
        response = client.post(
            reverse('order-place'),
            {'items': [{'book_id': book.id, 'quantity': 100}]},
            format='json',
        )
        assert response.status_code == 400
        assert response.data['success'] is False
        assert 'Insufficient stock' in response.data['message']

    def test_place_order_nonexistent_book_returns_400(self, api_client, customer):
        """Ordering a non-existent book returns 400."""
        client = _auth_client(api_client, customer, 'TestPass123!')
        response = client.post(
            reverse('order-place'),
            {'items': [{'book_id': 99999, 'quantity': 1}]},
            format='json',
        )
        assert response.status_code == 400

    def test_place_order_duplicate_book_ids_rejected(self, api_client, customer, book):
        """Duplicate book IDs in a single order are rejected."""
        client = _auth_client(api_client, customer, 'TestPass123!')
        response = client.post(
            reverse('order-place'),
            {'items': [{'book_id': book.id, 'quantity': 1}, {'book_id': book.id, 'quantity': 2}]},
            format='json',
        )
        assert response.status_code == 400

    def test_admin_cannot_place_order(self, api_client, admin_user, book):
        """Admin role is not allowed to place orders."""
        client = _auth_client(api_client, admin_user, 'AdminPass123!')
        response = client.post(
            reverse('order-place'),
            {'items': [{'book_id': book.id, 'quantity': 1}]},
            format='json',
        )
        assert response.status_code == 403

    def test_unauthenticated_cannot_place_order(self, api_client, book):
        """Unauthenticated request returns 401."""
        response = api_client.post(
            reverse('order-place'),
            {'items': [{'book_id': book.id, 'quantity': 1}]},
            format='json',
        )
        assert response.status_code == 401


@pytest.mark.django_db
class TestOrderList:
    def test_admin_can_list_all_orders(self, api_client, admin_user, customer, book):
        """Admin sees all orders."""
        cust_client = _auth_client(APIClient(), customer, 'TestPass123!')
        cust_client.post(reverse('order-place'), {'items': [{'book_id': book.id, 'quantity': 1}]}, format='json')

        admin_client = _auth_client(api_client, admin_user, 'AdminPass123!')
        response = admin_client.get(reverse('order-list'))
        assert response.status_code == 200
        assert response.data['data']['count'] >= 1

    def test_customer_cannot_list_all_orders(self, api_client, customer):
        """Customer cannot access the admin order list."""
        client = _auth_client(api_client, customer, 'TestPass123!')
        response = client.get(reverse('order-list'))
        assert response.status_code == 403

    def test_filter_orders_by_status(self, api_client, admin_user, customer, book):
        """Admin can filter orders by order_status."""
        cust_client = _auth_client(APIClient(), customer, 'TestPass123!')
        cust_client.post(reverse('order-place'), {'items': [{'book_id': book.id, 'quantity': 1}]}, format='json')

        admin_client = _auth_client(api_client, admin_user, 'AdminPass123!')
        response = admin_client.get(reverse('order-list'), {'order_status': 'Pending'})
        assert response.status_code == 200
        assert response.data['data']['count'] >= 1

    def test_filter_orders_by_payment_status(self, api_client, admin_user, customer, book):
        """Admin can filter orders by payment_status."""
        cust_client = _auth_client(APIClient(), customer, 'TestPass123!')
        cust_client.post(reverse('order-place'), {'items': [{'book_id': book.id, 'quantity': 1}]}, format='json')

        admin_client = _auth_client(api_client, admin_user, 'AdminPass123!')
        response = admin_client.get(reverse('order-list'), {'payment_status': 'Paid'})
        assert response.status_code == 200
        assert response.data['data']['count'] >= 1


@pytest.mark.django_db
class TestOrderDetail:
    def test_customer_can_view_own_order(self, api_client, customer, book):
        """Customer can retrieve their own order."""
        client = _auth_client(api_client, customer, 'TestPass123!')
        order_resp = client.post(
            reverse('order-place'), {'items': [{'book_id': book.id, 'quantity': 1}]}, format='json'
        )
        order_id = order_resp.data['data']['id']
        response = client.get(reverse('order-detail', args=[order_id]))
        assert response.status_code == 200
        assert response.data['customer_email'] == customer.email

    def test_customer_cannot_view_other_order(self, api_client, customer, admin_user, book):
        """Customer cannot view another customer's order."""
        other = User.objects.create_user(email='other@test.com', name='Other', password='TestPass123!')
        other_client = _auth_client(APIClient(), other, 'TestPass123!')
        order_resp = other_client.post(
            reverse('order-place'), {'items': [{'book_id': book.id, 'quantity': 1}]}, format='json'
        )
        order_id = order_resp.data['data']['id']

        client = _auth_client(api_client, customer, 'TestPass123!')
        response = client.get(reverse('order-detail', args=[order_id]))
        assert response.status_code == 403

    def test_admin_can_view_any_order(self, api_client, admin_user, customer, book):
        """Admin can view any customer's order."""
        cust_client = _auth_client(APIClient(), customer, 'TestPass123!')
        order_resp = cust_client.post(
            reverse('order-place'), {'items': [{'book_id': book.id, 'quantity': 1}]}, format='json'
        )
        order_id = order_resp.data['data']['id']

        admin_client = _auth_client(api_client, admin_user, 'AdminPass123!')
        response = admin_client.get(reverse('order-detail', args=[order_id]))
        assert response.status_code == 200


@pytest.mark.django_db
class TestOrderStatusUpdate:
    def test_admin_can_update_order_status(self, api_client, admin_user, customer, book):
        """Admin can change order status to Shipped."""
        cust_client = _auth_client(APIClient(), customer, 'TestPass123!')
        order_resp = cust_client.post(
            reverse('order-place'), {'items': [{'book_id': book.id, 'quantity': 1}]}, format='json'
        )
        order_id = order_resp.data['data']['id']

        admin_client = _auth_client(api_client, admin_user, 'AdminPass123!')
        response = admin_client.put(
            reverse('order-status-update', args=[order_id]),
            {'order_status': 'Shipped'},
            format='json',
        )
        assert response.status_code == 200
        assert response.data['success'] is True
        assert response.data['data']['order_status'] == 'Shipped'

    def test_customer_cannot_update_order_status(self, api_client, customer, book):
        """Customer cannot update order status."""
        client = _auth_client(api_client, customer, 'TestPass123!')
        order_resp = client.post(
            reverse('order-place'), {'items': [{'book_id': book.id, 'quantity': 1}]}, format='json'
        )
        order_id = order_resp.data['data']['id']
        response = client.put(
            reverse('order-status-update', args=[order_id]),
            {'order_status': 'Delivered'},
            format='json',
        )
        assert response.status_code == 403

    def test_update_nonexistent_order_returns_404(self, api_client, admin_user):
        """Updating a non-existent order returns 404."""
        admin_client = _auth_client(api_client, admin_user, 'AdminPass123!')
        response = admin_client.put(
            reverse('order-status-update', args=[99999]),
            {'order_status': 'Shipped'},
            format='json',
        )
        assert response.status_code == 404
