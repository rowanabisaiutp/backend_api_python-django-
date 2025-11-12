from django.apps import AppConfig

class LicenseConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'src.apps.license'
    verbose_name = 'Generador de Licencias'
    
    def ready(self):
        import src.apps.license.signals
