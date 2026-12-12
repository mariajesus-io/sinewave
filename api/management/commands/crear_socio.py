import getpass
import os

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from api.models import SocioIntegracion


class Command(BaseCommand):
    help = 'Crea una cuenta exclusiva para /api/v1/. La contraseña se lee del entorno o de forma oculta.'

    def add_arguments(self, parser):
        parser.add_argument('--username', default='soundshop')
        parser.add_argument('--nombre', default='SoundShop CL')

    @transaction.atomic
    def handle(self, *args, **options):
        if get_user_model().objects.filter(username=options['username']).exists():
            raise CommandError('Esa cuenta ya existe. No se modificó su contraseña ni sus permisos.')
        password = os.environ.get('INTEGRACION_PASSWORD') or getpass.getpass('Contraseña de integración: ')
        if len(password) < 12:
            raise CommandError('Usa una contraseña de al menos 12 caracteres.')
        user = get_user_model().objects.create_user(options['username'], password=password, is_staff=False, is_superuser=False)
        SocioIntegracion.objects.create(cuenta=user, nombre=options['nombre'])
        self.stdout.write(self.style.SUCCESS(f'Cuenta {user.username} creada para /api/v1/; sin acceso al panel ni a /api/v0/.'))
