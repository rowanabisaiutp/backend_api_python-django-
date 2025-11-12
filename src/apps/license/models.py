from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone

User = get_user_model()

class License(models.Model):
    """Modelo para almacenar las licencias generadas"""
    
    STATUS_CHOICES = [
        ('active', 'Activa'),
        ('inactive', 'Inactiva'),
        ('expired', 'Expirada'),
        ('revoked', 'Revocada'),
    ]
    
    license_key = models.CharField(max_length=16, unique=True, verbose_name="Clave de Licencia")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='licenses', verbose_name="Usuario")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active', verbose_name="Estado")
    generated_at = models.DateTimeField(auto_now_add=True, verbose_name="Generada el")
    expires_at = models.DateTimeField(null=True, blank=True, verbose_name="Expira el")
    last_used = models.DateTimeField(null=True, blank=True, verbose_name="Último uso")
    notes = models.TextField(blank=True, verbose_name="Notas")
    
    class Meta:
        verbose_name = "Licencia"
        verbose_name_plural = "Licencias"
        ordering = ['-generated_at']
    
    def __str__(self):
        return f"{self.formatted_license} - {self.user.get_full_name()}"
    
    @property
    def formatted_license(self):
        """Retorna la licencia formateada con guiones"""
        if len(self.license_key) == 16:
            return f"{self.license_key[:4]}-{self.license_key[4:8]}-{self.license_key[8:12]}-{self.license_key[12:16]}"
        return self.license_key
    
    def is_expired(self):
        """Verifica si la licencia ha expirado"""
        if self.expires_at:
            return timezone.now() > self.expires_at
        return False
    
    def is_active(self):
        """Verifica si la licencia está activa"""
        return self.status == 'active' and not self.is_expired()
