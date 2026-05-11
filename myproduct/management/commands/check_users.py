from django.core.management.base import BaseCommand
from myproduct.mongo_models import User

class Command(BaseCommand):
    help = 'Check existing users in the database'

    def handle(self, *args, **options):
        users = User.objects.all()
        
        self.stdout.write(f"Found {len(users)} users in database:")
        self.stdout.write("-" * 50)
        
        for user in users:
            self.stdout.write(f"Username: {user.username}")
            self.stdout.write(f"Email: {user.email}")
            self.stdout.write(f"Full Name: {user.full_name}")
            self.stdout.write(f"Category: {user.category}")
            self.stdout.write(f"Active: {user.is_active}")
            self.stdout.write(f"Verified: {user.is_verified}")
            self.stdout.write("-" * 30)
            
        if not users:
            self.stdout.write("No users found in database!")
