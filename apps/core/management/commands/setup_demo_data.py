from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from apps.core.models import UserProfile

class Command(BaseCommand):
    help = 'Set up demo data for the application'

    def handle(self, *args, **options):
        self.stdout.write('Setting up demo data...')

        # Create demo user if not exists
        if not User.objects.filter(username='demo').exists():
            user = User.objects.create_user(
                username='demo',
                email='demo@example.com',
                password='demo123',
                first_name='Demo',
                last_name='User'
            )
            UserProfile.objects.create(
                user=user,
                phone='+91-9876543210',
                location='Bangalore',
                bio='Demo user for testing the AI Job Pathfinder platform.'
            )
            self.stdout.write(
                self.style.SUCCESS('Created demo user (username: demo, password: demo123)')
            )
        else:
            self.stdout.write('Demo user already exists')

        self.stdout.write(
            self.style.SUCCESS('Demo data setup completed!')
        )
