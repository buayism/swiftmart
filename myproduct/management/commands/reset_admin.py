from django.core.management.base import BaseCommand
from django.contrib.auth.hashers import make_password

class Command(BaseCommand):
    help = 'Make an existing user an admin and reset their password'

    def add_arguments(self, parser):
        parser.add_argument('username', type=str, help='Username to make admin')
        parser.add_argument('--password', type=str, help='New password', default='admin123')

    def handle(self, *args, **options):
        username = options['username']
        new_password = options['password']
        
        try:
            # Get raw MongoDB connection
            from pymongo import MongoClient
            
            client = MongoClient("mongodb+srv://marlon:Mongo2604@cluster0.8m2lu.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0")
            db = client.nup
            
            # Hash the new password
            hashed_password = make_password(new_password)
            
            # Update user category and password directly
            result = db.users.update_one(
                {"username": username},
                {"$set": {
                    "category": "Admin",
                    "password": hashed_password,
                    "is_active": True,
                    "is_verified": True,
                    "email_verified": True
                }}
            )
            
            if result.matched_count > 0:
                self.stdout.write(
                    self.style.SUCCESS(f'Successfully updated "{username}"!')
                )
                self.stdout.write("=" * 50)
                self.stdout.write(f'Username: {username}')
                self.stdout.write(f'New Password: {new_password}')
                self.stdout.write(f'Role: Admin')
                self.stdout.write(f'Login at: http://localhost:8000/login/')
                self.stdout.write("=" * 50)
            else:
                self.stdout.write(
                    self.style.ERROR(f'User "{username}" not found!')
                )
                
                # Show available users
                users = list(db.users.find({}, {"username": 1, "email": 1, "category": 1}))
                self.stdout.write("\nAvailable users:")
                for user in users:
                    self.stdout.write(f"- {user.get('username')} ({user.get('email')}) - {user.get('category', 'Unknown')}")
                
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Error: {str(e)}')
            )
