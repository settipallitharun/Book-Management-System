"""
Payment Gateway Abstraction Layer
----------------------------------
Supports mock payments out of the box.
To integrate Stripe or Razorpay, implement the respective subclass
and set PAYMENT_BACKEND in settings.py.

Usage:
    from apps.orders.payment.gateway import get_payment_gateway
    gateway = get_payment_gateway()
    result = gateway.charge(amount=99.99, currency='USD', token='tok_visa')
"""
from abc import ABC, abstractmethod
from decimal import Decimal


class PaymentResult:
    def __init__(self, success: bool, transaction_id: str = '', message: str = ''):
        self.success = success
        self.transaction_id = transaction_id
        self.message = message


class BasePaymentGateway(ABC):
    @abstractmethod
    def charge(self, amount: Decimal, currency: str, token: str) -> PaymentResult:
        """Charge the customer. Returns a PaymentResult."""

    @abstractmethod
    def refund(self, transaction_id: str) -> PaymentResult:
        """Refund a previous charge."""


class MockPaymentGateway(BasePaymentGateway):
    """Always succeeds — used for development and testing."""

    def charge(self, amount: Decimal, currency: str = 'USD', token: str = '') -> PaymentResult:
        return PaymentResult(success=True, transaction_id=f'mock_txn_{id(amount)}', message='Mock payment successful.')

    def refund(self, transaction_id: str) -> PaymentResult:
        return PaymentResult(success=True, transaction_id=transaction_id, message='Mock refund successful.')


class StripePaymentGateway(BasePaymentGateway):
    """
    Stripe integration skeleton.
    Install: pip install stripe
    Set STRIPE_SECRET_KEY in .env
    """

    def __init__(self):
        import stripe
        from django.conf import settings
        stripe.api_key = getattr(settings, 'STRIPE_SECRET_KEY', '')
        self.stripe = stripe

    def charge(self, amount: Decimal, currency: str = 'USD', token: str = '') -> PaymentResult:
        try:
            charge = self.stripe.Charge.create(
                amount=int(amount * 100),  # Stripe uses cents
                currency=currency.lower(),
                source=token,
            )
            return PaymentResult(success=True, transaction_id=charge['id'], message='Stripe charge successful.')
        except self.stripe.error.StripeError as e:
            return PaymentResult(success=False, message=str(e))

    def refund(self, transaction_id: str) -> PaymentResult:
        try:
            refund = self.stripe.Refund.create(charge=transaction_id)
            return PaymentResult(success=True, transaction_id=refund['id'], message='Stripe refund successful.')
        except self.stripe.error.StripeError as e:
            return PaymentResult(success=False, message=str(e))


def get_payment_gateway() -> BasePaymentGateway:
    """Factory: returns the configured payment gateway."""
    from django.conf import settings
    backend = getattr(settings, 'PAYMENT_BACKEND', 'mock')
    if backend == 'stripe':
        return StripePaymentGateway()
    return MockPaymentGateway()
