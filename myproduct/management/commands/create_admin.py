from django.core.management.base import BaseCommand
from myproduct.mongo_models import User
import secrets
from django.contrib.auth.hashers import make_password

class Command(BaseCommand):
    help = 'Create a MongoDB admin user'

    def add_arguments(self, parser):
        parser.add_argument('--username', type=str, help='Admin username', default='admin')
        parser.add_argument('--email', type=str, help='Admin email', default='admin@agromarket.com')
        parser.add_argument('--password', type=str, help='Admin password', default='admin123')
        parser.add_argument('--name', type=str, help='Admin full name', default='System Administrator')

    def handle(self, *args, **options):
        username = options['username']
        email = options['email']
        password = options['password']
        full_name = options['name']
        
        # Check if admin already exists
        if User.objects(username=username).first():
            self.stdout.write(
                self.style.WARNING(f'Admin user "{username}" already exists!')
            )
            return
            
        if User.objects(email=email).first():
            self.stdout.write(
                self.style.WARNING(f'User with email "{email}" already exists!')
            )
            return

        # Create admin user
        admin_user = User(
            username=username,
            email=email,
            password=make_password(password),
            full_name=full_name,
            category='Admin',
            phone_number='0700000000',
            location='Kampala',
            gender='M',  # Default to Male (required field)
            is_verified=True,
            email_verified=True,
            is_active=True
        )
        
        admin_user.save()
        
        self.stdout.write(
            self.style.SUCCESS(f'Successfully created admin user "{username}"')
        )
        self.stdout.write(f'Username: {username}')
        self.stdout.write(f'Email: {email}')
        self.stdout.write(f'Password: {password}')
        self.stdout.write(f'Login at: http://localhost:8000/login/')
