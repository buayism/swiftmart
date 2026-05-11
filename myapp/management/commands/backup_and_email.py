# myapp/management/commands/backup_and_email.py

import os
import time
from django.core.mail import EmailMessage
from django.core.management.base import BaseCommand
from django.conf import settings
from django.core.files.storage import default_storage

class Command(BaseCommand):
    help = 'Backup the database and email it'

    def handle(self, *args, **kwargs):
        # Get the current date and time for the backup filename
        timestamp = time.strftime('%Y%m%d%H%M%S')
        backup_dir = os.path.join(settings.BASE_DIR, 'backups')
        os.makedirs(backup_dir, exist_ok=True)

        backup_path = os.path.join(backup_dir, f'backup_{timestamp}.sql')

        # Adjust the following line according to your database engine
        if 'sqlite' in settings.DATABASES['default']['ENGINE']:
            db_path = settings.DATABASES['default']['NAME']
            os.system(f'cp {db_path} {backup_path}')
        elif 'postgresql' in settings.DATABASES['default']['ENGINE']:
            db_name = settings.DATABASES['default']['NAME']
            user = settings.DATABASES['default']['USER']
            password = settings.DATABASES['default']['PASSWORD']
            host = settings.DATABASES['default']['HOST']
            os.system(f'PGPASSWORD={password} pg_dump -U {user} -h {host} -F c {db_name} > {backup_path}')
        elif 'mysql' in settings.DATABASES['default']['ENGINE']:
            db_name = settings.DATABASES['default']['NAME']
            user = settings.DATABASES['default']['USER']
            password = settings.DATABASES['default']['PASSWORD']
            host = settings.DATABASES['default']['HOST']
            os.system(f'mysqldump -u {user} -p{password} -h {host} {db_name} > {backup_path}')
        else:
            self.stdout.write(self.style.ERROR('Unsupported database engine'))

        self.stdout.write(self.style.SUCCESS(f'Database backup completed: {backup_path}'))

        # Email the backup file
        self.send_backup_email(backup_path)

    def send_backup_email(self, backup_path):
        email = EmailMessage(
            subject='Database Backup',
            body='Please find the attached database backup.',
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[settings.ADMIN_EMAIL],  # Add your admin email here
        )
        email.attach_file(backup_path)
        email.send()

        self.stdout.write(self.style.SUCCESS(f'Backup emailed to {settings.ADMIN_EMAIL}'))
