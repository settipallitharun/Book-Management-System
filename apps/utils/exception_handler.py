import logging
from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status

logger = logging.getLogger('bookstore')


def custom_exception_handler(exc, context):
    """
    Intercept every DRF exception and return a consistent error envelope:
        { "success": false, "message": "..." }
    Unhandled exceptions fall through as HTTP 500.
    """
    response = exception_handler(exc, context)

    if response is not None:
        message = _extract_message(response.data)
        # Log 5xx server-side errors
        if response.status_code >= 500:
            view = context.get('view')
            logger.error('Server error in %s: %s', view.__class__.__name__, message, exc_info=exc)
        response.data = {'success': False, 'message': message}
        return response

    # Truly unhandled exception → 500
    view = context.get('view')
    logger.exception('Unhandled exception in %s', getattr(view, '__class__', {__name__: 'unknown'}).__name__)
    return Response(
        {'success': False, 'message': 'Internal server error. Please try again later.'},
        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )


def _extract_message(data):
    """Flatten DRF's nested validation error dicts into a single readable string."""
    if isinstance(data, dict):
        # 'detail' is the standard DRF key for auth/permission errors
        if 'detail' in data:
            return str(data['detail'])
        # Return the first field-level error with its field name
        for key, value in data.items():
            if isinstance(value, list) and value:
                return f"{key}: {value[0]}"
            if isinstance(value, str):
                return f"{key}: {value}"
        return str(data)
    if isinstance(data, list) and data:
        return str(data[0])
    return str(data)
