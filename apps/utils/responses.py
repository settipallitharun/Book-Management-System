import logging
from rest_framework.response import Response

logger = logging.getLogger('bookstore')


def success_response(data=None, message='Success', status=200):
    """
    Unified success envelope.
    Shape: { "success": true, "message": "...", "data": {...} }
    """
    return Response({'success': True, 'message': message, 'data': data}, status=status)


def error_response(message='An error occurred.', status=400):
    """
    Unified error envelope.
    Shape: { "success": false, "message": "..." }
    """
    return Response({'success': False, 'message': message}, status=status)
