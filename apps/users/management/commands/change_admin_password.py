from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from apps.users.models import User


class Command(BaseCommand):
    help = 'Change the password for an existing admin user.'

    def add_arguments(self, parser):
        parser.add_argument('--email', required=True, help='Admin email address')
        parser.add_argument('--password', required=True, help='New password')

    def handle(self, *args, **options):
        email = options['email']
        new_password = options['password']

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            raise CommandError(f'No user found with email: {email}')

        # Run Django's built-in password validators
        try:
            validate_password(new_password, user)
        except ValidationError as e:
            raise CommandError(f'Password validation failed: {", ".join(e.messages)}')

        user.set_password(new_password)  # PBKDF2-hashes the password
        user.save(update_fields=['password'])

        self.stdout.write(self.style.SUCCESS(
            f'✅ Password updated successfully for {email}'
        ))
