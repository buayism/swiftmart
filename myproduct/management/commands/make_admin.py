from django.core.management.base import BaseCommand
from myproduct.mongo_models import User

class Command(BaseCommand):
    help = 'Make an existing user an admin'

    def add_arguments(self, parser):
        parser.add_argument('username', type=str, help='Username to make admin')

    def handle(self, *args, **options):
        username = options['username']
        
        try:
            # Use raw MongoDB query to avoid schema issues
            from mongoengine import connect
            from pymongo import MongoClient
            
            # Get raw MongoDB connection
            client = MongoClient("mongodb+srv://marlon:Mongo2604@cluster0.8m2lu.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0")
            db = client.nup
            
            # Update user category directly
            result = db.users.update_one(
                {"username": username},
                {"$set": {"category": "Admin"}}
            )
            
            if result.matched_count > 0:
                self.stdout.write(
                    self.style.SUCCESS(f'Successfully made "{username}" an admin!')
                )
                self.stdout.write(f'You can now login at: http://localhost:8000/login/')
                self.stdout.write(f'Username: {username}')
            else:
                self.stdout.write(
                    self.style.ERROR(f'User "{username}" not found!')
                )
                
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Error: {str(e)}')
            )
