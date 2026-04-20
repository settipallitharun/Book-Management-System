from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from apps.users.models import User


class Command(BaseCommand):
    help = 'Create an additional admin user.'

    def add_arguments(self, parser):
        parser.add_argument('--email', required=True, help='New admin email')
        parser.add_argument('--password', required=True, help='New admin password')
        parser.add_argument('--name', required=True, help='New admin display name')

    def handle(self, *args, **options):
        email = options['email']
        password = options['password']
        name = options['name']

        if User.objects.filter(email=email).exists():
            raise CommandError(f'A user with email "{email}" already exists.')

        try:
            validate_password(password)
        except ValidationError as e:
            raise CommandError(f'Password validation failed: {", ".join(e.messages)}')

        user = User.objects.create_superuser(email=email, name=name, password=password)

        self.stdout.write(self.style.SUCCESS(
            f'✅ Admin user created: {user.email} (role={user.role})'
        ))
