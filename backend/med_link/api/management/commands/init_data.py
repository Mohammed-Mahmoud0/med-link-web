from django.core.management.base import BaseCommand
from api.models import User, Specialty


class Command(BaseCommand):
    help = 'Create initial data for the application'

    def handle(self, *args, **kwargs):
        # Create admin user
        if not User.objects.filter(username='admin').exists():
            admin = User.objects.create_superuser(
                username='admin',
                email='admin@medlink.com',
                password='admin123',
                first_name='Admin',
                last_name='User',
                role='admin',
                is_approved=True
            )
            self.stdout.write(self.style.SUCCESS('Admin user created: admin / admin123'))

        # Create specialties
        specialties = [
            {'name': 'Cardiology', 'description': 'Heart and cardiovascular system', 'icon': '❤️'},
            {'name': 'Dermatology', 'description': 'Skin, hair, and nails', 'icon': '🩺'},
            {'name': 'Neurology', 'description': 'Brain and nervous system', 'icon': '🧠'},
            {'name': 'Pediatrics', 'description': 'Children\'s health', 'icon': '👶'},
            {'name': 'Orthopedics', 'description': 'Bones, joints, and muscles', 'icon': '🦴'},
            {'name': 'Psychiatry', 'description': 'Mental health', 'icon': '💭'},
            {'name': 'General Medicine', 'description': 'General health and wellness', 'icon': '⚕️'},
            {'name': 'ENT', 'description': 'Ear, Nose, and Throat', 'icon': '👂'},
            {'name': 'Ophthalmology', 'description': 'Eye care', 'icon': '👁️'},
            {'name': 'Dentistry', 'description': 'Dental and oral health', 'icon': '🦷'},
        ]

        for spec in specialties:
            Specialty.objects.get_or_create(
                name=spec['name'],
                defaults={
                    'description': spec['description'],
                    'icon': spec['icon']
                }
            )

        self.stdout.write(self.style.SUCCESS('Successfully created initial data!'))
        self.stdout.write(self.style.SUCCESS(f'Created {len(specialties)} specialties'))
