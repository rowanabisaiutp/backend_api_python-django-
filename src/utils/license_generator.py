import random
import string
from datetime import datetime, timedelta

class LicenseGenerator:
    """Generador de licencias de 16 dígitos con números y letras mayúsculas"""
    
    @staticmethod
    def generate_license():
        """Genera una licencia de 16 caracteres con números y letras mayúsculas"""
        characters = string.ascii_uppercase + string.digits
        license_key = ''.join(random.choice(characters) for _ in range(16))
        return license_key
    
    @staticmethod
    def generate_multiple_licenses(count=1):
        """Genera múltiples licencias"""
        return [LicenseGenerator.generate_license() for _ in range(count)]
    
    @staticmethod
    def validate_license_format(license_key):
        """Valida que la licencia tenga el formato correcto"""
        if len(license_key) != 16:
            return False
        return all(c.isalnum() and c.isupper() for c in license_key)
    
    @staticmethod
    def format_license(license_key):
        """Formatea la licencia en grupos de 4 caracteres"""
        if len(license_key) != 16:
            return license_key
        return f"{license_key[:4]}-{license_key[4:8]}-{license_key[8:12]}-{license_key[12:16]}"
