from django.db import models
from apps.users.models import User
from apps.books.models import Book
import uuid


class Order(models.Model):
    class OrderStatus(models.TextChoices):
        PENDING = 'Pending', 'Pending'
        SHIPPED = 'Shipped', 'Shipped'
        DELIVERED = 'Delivered', 'Delivered'
        CANCELLED = 'Cancelled', 'Cancelled'

    class PaymentStatus(models.TextChoices):
        PENDING = 'Pending', 'Pending'
        PAID = 'Paid', 'Paid'
        FAILED = 'Failed', 'Failed'
        REFUNDED = 'Refunded', 'Refunded'

    order_id = models.CharField(max_length=36, unique=True, default=uuid.uuid4, editable=False, db_index=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders')
    order_status = models.CharField(max_length=20, choices=OrderStatus.choices, default=OrderStatus.PENDING)
    payment_status = models.CharField(max_length=20, choices=PaymentStatus.choices, default=PaymentStatus.PENDING)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    # Snapshot of user info at order time
    customer_name = models.CharField(max_length=150)
    customer_email = models.EmailField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'orders'
        ordering = ['-created_at']
        indexes = [models.Index(fields=['user', 'order_status'])]

    def __str__(self):
        return f"Order #{self.order_id} by {self.customer_email} [{self.order_status}]"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    book = models.ForeignKey(Book, on_delete=models.PROTECT, related_name='order_items')
    quantity = models.PositiveIntegerField()
    # Snapshot of price at order time
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        db_table = 'order_items'
        unique_together = ('order', 'book')

    def __str__(self):
        return f"{self.quantity}x {self.book.title} in Order #{self.order.id}"

    @property
    def subtotal(self):
        return self.unit_price * self.quantity


class Cart(models.Model):
    """
    Shopping cart for a user before checkout.
    One-to-one relationship with User — each user has one active cart.
    """
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='cart')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'carts'

    def __str__(self):
        return f"Cart of {self.user.name}"

    def get_total(self):
        """Calculate total cart amount."""
        return sum(item.subtotal for item in self.items.all())


class CartItem(models.Model):
    """
    Individual items in a cart.
    unique_together ensures a book appears only once per cart.
    """
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='cart_items')
    quantity = models.PositiveIntegerField(default=1)
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'cart_items'
        unique_together = ('cart', 'book')

    def __str__(self):
        return f"{self.quantity}x {self.book.title} in {self.cart.user.name}'s cart"

    @property
    def subtotal(self):
        """Calculate line total (quantity × book price)."""
        return self.book.price * self.quantity
