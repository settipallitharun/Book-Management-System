import logging
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from rest_framework.throttling import AnonRateThrottle
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from drf_spectacular.utils import extend_schema, OpenApiExample, OpenApiResponse
from .serializers import RegisterSerializer, UserSerializer
from apps.utils.responses import success_response

logger = logging.getLogger('bookstore')


class RegisterRateThrottle(AnonRateThrottle):
    """5 registration attempts per minute per IP."""
    rate = '5/minute'
    scope = 'register'


class LoginRateThrottle(AnonRateThrottle):
    """10 login attempts per minute per IP."""
    rate = '10/minute'
    scope = 'login'


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    """Extend the default JWT response to include user profile data."""

    def validate(self, attrs):
        data = super().validate(attrs)
        data['user'] = UserSerializer(self.user).data
        # Log successful login
        logger.info('User logged in: %s (role=%s)', self.user.email, self.user.role)
        return data


@extend_schema(tags=['Auth'])
class RegisterView(APIView):
    """
    POST — Public. Register a new Customer or Admin account.
    Rate limited to 5 requests/minute per IP.
    """
    permission_classes = [AllowAny]
    throttle_classes = [RegisterRateThrottle]

    @extend_schema(
        summary='Register a new user',
        description=(
            'Creates a new user account. Role defaults to Customer. '
            'Password is validated against Django\'s password policy and stored as a PBKDF2 hash.'
        ),
        request=RegisterSerializer,
        responses={
            201: RegisterSerializer,
            400: OpenApiResponse(description='Validation error (duplicate email, weak password, etc.)'),
            429: OpenApiResponse(description='Rate limit exceeded'),
        },
        examples=[
            OpenApiExample(
                'Customer Registration',
                value={
                    'name': 'John Doe',
                    'email': 'john@example.com',
                    'password': 'SecurePass123!',
                    'role': 'Customer',
                },
                request_only=True,
            )
        ],
    )
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        logger.info('New user registered: %s (role=%s)', user.email, user.role)
        return success_response(
            data=UserSerializer(user).data,
            message='User registered successfully.',
            status=201,
        )


@extend_schema(
    tags=['Auth'],
    summary='Login and obtain JWT tokens',
    description=(
        'Authenticates with email + password and returns a short-lived access token (1 hour) '
        'and a rotating refresh token (7 days). Include the access token as '
        '`Authorization: Bearer <token>` on all protected endpoints.'
    ),
    responses={
        200: OpenApiResponse(description='JWT access + refresh tokens with user profile'),
        401: OpenApiResponse(description='Invalid credentials'),
        429: OpenApiResponse(description='Rate limit exceeded'),
    },
    examples=[
        OpenApiExample(
            'Login Example',
            value={'email': 'admin@bookstore.com', 'password': 'Admin@1234'},
            request_only=True,
        ),
        OpenApiExample(
            'Login Response',
            value={
                'access': '<jwt_access_token>',
                'refresh': '<jwt_refresh_token>',
                'user': {'id': 1, 'name': 'Super Admin', 'email': 'admin@bookstore.com', 'role': 'Admin'},
            },
            response_only=True,
        ),
    ],
)
class LoginView(TokenObtainPairView):
    """
    POST — Public. Login with email + password, receive JWT tokens.
    Rate limited to 10 requests/minute per IP.
    """
    serializer_class = CustomTokenObtainPairSerializer
    throttle_classes = [LoginRateThrottle]
