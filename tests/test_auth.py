import pytest
from django.urls import reverse
from rest_framework.test import APIClient
from apps.users.models import User


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def customer(db):
    return User.objects.create_user(
        email='customer@test.com', name='Test Customer', password='TestPass123!'
    )


@pytest.fixture
def admin_user(db):
    return User.objects.create_superuser(
        email='admin@test.com', name='Test Admin', password='AdminPass123!'
    )


@pytest.mark.django_db
class TestAuthAPIs:
    def test_register_customer_success(self, api_client):
        """Successful registration returns 201 with user data."""
        data = {'name': 'New User', 'email': 'new@test.com', 'password': 'NewPass123!', 'role': 'Customer'}
        response = api_client.post(reverse('register'), data)
        assert response.status_code == 201
        assert response.data['success'] is True
        assert response.data['data']['email'] == 'new@test.com'
        assert response.data['data']['role'] == 'Customer'

    def test_register_admin_role(self, api_client):
        """Admin role can be set at registration."""
        data = {'name': 'Admin', 'email': 'admin2@test.com', 'password': 'AdminPass123!', 'role': 'Admin'}
        response = api_client.post(reverse('register'), data)
        assert response.status_code == 201
        assert response.data['data']['role'] == 'Admin'

    def test_register_duplicate_email_rejected(self, api_client, customer):
        """Duplicate email returns 400."""
        data = {'name': 'Dup', 'email': customer.email, 'password': 'TestPass123!'}
        response = api_client.post(reverse('register'), data)
        assert response.status_code == 400
        assert response.data['success'] is False

    def test_register_weak_password_rejected(self, api_client):
        """Common/weak passwords are rejected by Django's validators."""
        data = {'name': 'User', 'email': 'weak@test.com', 'password': '123456'}
        response = api_client.post(reverse('register'), data)
        assert response.status_code == 400

    def test_login_success_returns_tokens_and_user(self, api_client, customer):
        """Successful login returns access token, refresh token, and user profile."""
        response = api_client.post(reverse('login'), {'email': customer.email, 'password': 'TestPass123!'})
        assert response.status_code == 200
        assert 'access' in response.data
        assert 'refresh' in response.data
        assert response.data['user']['email'] == customer.email

    def test_login_wrong_password_returns_401(self, api_client, customer):
        """Wrong password returns 401."""
        response = api_client.post(reverse('login'), {'email': customer.email, 'password': 'WrongPass!'})
        assert response.status_code == 401
        assert response.data['success'] is False

    def test_login_nonexistent_user_returns_401(self, api_client):
        """Login with unknown email returns 401."""
        response = api_client.post(reverse('login'), {'email': 'nobody@test.com', 'password': 'Pass123!'})
        assert response.status_code == 401

    def test_protected_route_without_token_returns_401(self, api_client):
        """Accessing a protected endpoint without a token returns 401."""
        response = api_client.get(reverse('order-list'))
        assert response.status_code == 401
        assert response.data['success'] is False

    def test_protected_route_with_invalid_token_returns_401(self, api_client):
        """Tampered/invalid token returns 401."""
        api_client.credentials(HTTP_AUTHORIZATION='Bearer invalid.token.here')
        response = api_client.get(reverse('order-list'))
        assert response.status_code == 401
