import logging
from datetime import datetime

logger = logging.getLogger('bookstore')


class NotificationService:
    """
    Service for handling notifications.
    Currently logs to file, but can be extended to send emails, SMS, etc.
    """

    @staticmethod
    def order_placed(order):
        """
        Log notification when order is placed.
        Returns a notification message.
        """
        message = f"Order #{order.order_id} placed by {order.customer_email} at {order.created_at}"
        logger.info(f"[ORDER_PLACED] {message}")
        return {
            'type': 'ORDER_PLACED',
            'message': message,
            'order_id': order.order_id,
            'timestamp': order.created_at.isoformat(),
            'status': 'Pending'
        }

    @staticmethod
    def order_payment_received(order):
        """Log notification when payment is received."""
        message = f"Payment received for Order #{order.order_id}. Amount: ${order.total_amount}"
        logger.info(f"[PAYMENT_RECEIVED] {message}")
        return {
            'type': 'PAYMENT_RECEIVED',
            'message': message,
            'order_id': order.order_id,
            'amount': str(order.total_amount),
            'timestamp': datetime.now().isoformat(),
        }

    @staticmethod
    def order_shipped(order):
        """Log notification when order is shipped."""
        message = f"Order #{order.order_id} has been shipped."
        logger.info(f"[ORDER_SHIPPED] {message}")
        return {
            'type': 'ORDER_SHIPPED',
            'message': message,
            'order_id': order.order_id,
            'timestamp': datetime.now().isoformat(),
        }

    @staticmethod
    def order_delivered(order):
        """Log notification when order is delivered."""
        message = f"Order #{order.order_id} delivered to {order.customer_email}"
        logger.info(f"[ORDER_DELIVERED] {message}")
        return {
            'type': 'ORDER_DELIVERED',
            'message': message,
            'order_id': order.order_id,
            'timestamp': datetime.now().isoformat(),
        }

    @staticmethod
    def insufficient_stock(book, requested_qty, available_qty):
        """Log notification for insufficient stock."""
        message = f"Insufficient stock for {book.title}. Requested: {requested_qty}, Available: {available_qty}"
        logger.warning(f"[INSUFFICIENT_STOCK] {message}")
        return {
            'type': 'INSUFFICIENT_STOCK',
            'message': message,
            'book_id': book.id,
            'book_title': book.title,
            'timestamp': datetime.now().isoformat(),
        }

    @staticmethod
    def generate_invoice(order):
        """
        Generate a simple invoice response.
        Contains order details and item breakdowns.
        """
        invoice = {
            'invoice_id': order.order_id,
            'date': order.created_at.isoformat(),
            'status': order.order_status,
            'payment_status': order.payment_status,
            'customer': {
                'name': order.customer_name,
                'email': order.customer_email,
            },
            'items': [],
            'summary': {
                'subtotal': 0,
                'total_items': 0,
                'total_amount': str(order.total_amount),
            }
        }

        for item in order.items.all():
            invoice['items'].append({
                'book_id': item.book.id,
                'title': item.book.title,
                'authors': item.book.authors,
                'quantity': item.quantity,
                'unit_price': str(item.unit_price),
                'line_total': str(item.subtotal),
            })
            invoice['summary']['subtotal'] = str(float(invoice['summary']['subtotal']) + float(item.subtotal))
            invoice['summary']['total_items'] += item.quantity

        return invoice
