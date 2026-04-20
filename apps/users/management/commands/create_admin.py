from django.core.management.base import BaseCommand
from django.contrib.auth.hashers import make_password
from apps.users.models import User

DEFAULT_EMAIL = 'admin@bookstore.com'
DEFAULT_PASSWORD = 'Admin@1234'


class Command(BaseCommand):
    help = 'Create a default admin user for initial setup. For development/demo only.'

    def add_arguments(self, parser):
        parser.add_argument('--email', default=DEFAULT_EMAIL, help='Admin email address')
        parser.add_argument('--password', default=DEFAULT_PASSWORD, help='Admin password')
        parser.add_argument('--name', default='Super Admin', help='Admin display name')

    def handle(self, *args, **options):
        email = options['email']
        password = options['password']
        name = options['name']

        if User.objects.filter(email=email).exists():
            self.stdout.write(self.style.WARNING(
                f'Admin user "{email}" already exists. Skipping creation.\n'
                f'To reset password, run: python manage.py change_admin_password --email {email}'
            ))
            return

        # Django's create_superuser calls set_password() internally — password is PBKDF2-hashed
        user = User.objects.create_superuser(
            email=email,
            name=name,
            password=password,
        )

        self.stdout.write(self.style.SUCCESS(
            f'\n✅ Admin user created successfully!'
            f'\n   Email    : {user.email}'
            f'\n   Role     : {user.role}'
            f'\n   Password : {password}'
            f'\n   Hashed   : {user.password[:30]}...'
            f'\n\n⚠️  SECURITY: Change this password immediately!'
            f'\n   Run: python manage.py change_admin_password --email {email} --password <new_password>'
        ))
