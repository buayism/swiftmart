import os
import smtplib
import mimetypes
from email.message import EmailMessage
from datetime import datetime
from django.conf import settings
from django.core.wsgi import get_wsgi_application

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'inventoryptoject.settings')
application = get_wsgi_application()

# Configure the backup (retrieve from Django settings)
DB_NAME = settings.DATABASES['default']['NAME']
DB_USER = settings.DATABASES['default']['USER']
DB_PASSWORD = settings.DATABASES['default']['PASSWORD']
DB_HOST = settings.DATABASES['default']['HOST']
EMAIL_RECIPIENT = 'marlonpius163@gmail.com'

# Get the directory of the current script
current_dir = os.path.dirname(os.path.abspath(__file__))

# File name based on the current time
backup_file = os.path.join(current_dir, f'{DB_NAME}_backup_{datetime.now().strftime("%Y%m%d%H%M%S")}.sql')

# Command to dump the database
dump_cmd = f'pg_dump -U {DB_USER} -h {DB_HOST} -F c {DB_NAME} > {backup_file}'

# Dump the database
os.system(dump_cmd)

# Email the backup file
def send_email_with_attachment(subject, body, to, attachment_path):
    msg = EmailMessage()
    msg['Subject'] = subject
    msg['From'] = settings.DEFAULT_FROM_EMAIL
    msg['To'] = to
    msg.set_content(body)

    # Add the attachment
    ctype, encoding = mimetypes.guess_type(attachment_path)
    if ctype is None or encoding is not None:
        ctype = 'application/octet-stream'
    maintype, subtype = ctype.split('/', 1)
    
    with open(attachment_path, 'rb') as fp:
        msg.add_attachment(fp.read(), maintype=maintype, subtype=subtype, filename=os.path.basename(attachment_path))
    
    # Send the email
    with smtplib.SMTP(settings.EMAIL_HOST, settings.EMAIL_PORT) as server:
        server.login(settings.EMAIL_HOST_USER, settings.EMAIL_HOST_PASSWORD)
        server.send_message(msg)

# Call the function to send the email
send_email_with_attachment(
    subject=f'Database Backup - {DB_NAME}',
    body='Attached is the latest backup of your database.',
    to=EMAIL_RECIPIENT,
    attachment_path=backup_file
)
