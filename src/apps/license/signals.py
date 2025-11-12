from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone
from datetime import timedelta
import sys
import os

# Agregar el directorio src al path para importar utils
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))
from utils.license_generator import LicenseGenerator
from .models import License

# Importar el modelo de usuario directamente
from src.apps.users.models import Users

@receiver(post_save, sender=Users)
def generate_license_for_admin(sender, instance, created, **kwargs):
    """
    Genera automáticamente una licencia cuando se registra un administrador
    """
    if created and instance.rol == 'admin':
        try:
            # Generar una nueva licencia
            license_key = LicenseGenerator.generate_license()
            
            # Verificar que la licencia no exista (muy poco probable pero por seguridad)
            while License.objects.filter(license_key=license_key).exists():
                license_key = LicenseGenerator.generate_license()
            
            # Crear la licencia con fecha de expiración de 1 año
            expires_at = timezone.now() + timedelta(days=365)
            
            License.objects.create(
                license_key=license_key,
                user=instance,
                status='active',
                expires_at=expires_at,
                notes=f'Licencia generada automáticamente para el administrador {instance.get_full_name()}'
            )
            
            print(f"✅ Licencia generada automáticamente para {instance.get_full_name()}: {license_key}")
            
        except Exception as e:
            print(f"❌ Error al generar licencia para {instance.get_full_name()}: {str(e)}")
