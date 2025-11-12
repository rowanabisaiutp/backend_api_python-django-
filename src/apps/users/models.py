from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone

class Users(AbstractUser):
    user_id = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=100, blank=True, null=True)
    apellido = models.CharField(max_length=100, blank=True, null=True)
    correo = models.EmailField(max_length=150, unique=True, blank=True, null=True)
    password_hash = models.CharField(max_length=255, blank=True, null=True)
    rol = models.CharField(max_length=20, choices=[
        ('cajero', 'Cajero'),
        ('admin', 'Administrador'),
        ('supervisor', 'Supervisor')
    ], blank=True, null=True)
    activo = models.BooleanField(default=True)
    fecha_registro = models.DateTimeField(auto_now_add=True)
    ultimo_login = models.DateTimeField(null=True, blank=True)
    license_key = models.CharField(max_length=16, unique=True, null=True, blank=True, verbose_name="Clave de Licencia")
    
    # Configuración de tienda
    tipo_tienda = models.CharField(max_length=20, choices=[
        ('farmacia', 'Farmacia'),
        ('abarrotes', 'Abarrotes'),
        ('general', 'General')
    ], default='general', verbose_name="Tipo de Tienda")
    nombre_tienda = models.CharField(max_length=200, blank=True, null=True, verbose_name="Nombre de Tienda")
    telefono_tienda = models.CharField(max_length=20, blank=True, null=True, verbose_name="Teléfono de Tienda")
    direccion_tienda = models.TextField(blank=True, null=True, verbose_name="Dirección de Tienda")
    rfc_tienda = models.CharField(max_length=13, blank=True, null=True, verbose_name="RFC de Tienda")
    clave_interior = models.CharField(max_length=20, blank=True, null=True, verbose_name="Clave Interior")
    codigo_postal = models.CharField(max_length=10, blank=True, null=True, verbose_name="Código Postal")
    
    # Redefinir campos para evitar conflictos
    groups = models.ManyToManyField(
        'auth.Group',
        verbose_name='groups',
        blank=True,
        help_text='The groups this user belongs to.',
        related_name='custom_users',
        related_query_name='custom_user',
    )
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        verbose_name='user permissions',
        blank=True,
        help_text='Specific permissions for this user.',
        related_name='custom_users',
        related_query_name='custom_user',
    )
    
    class Meta:
        # Evitar conflictos con el modelo User de Django
        db_table = 'users_users'
        verbose_name = 'Usuario'
        verbose_name_plural = 'Usuarios'

    def __str__(self):
        return f"{self.nombre} {self.apellido}"
    
    def get_full_name(self):
        """Retorna el nombre completo del usuario"""
        return f"{self.nombre} {self.apellido}".strip()
    
    def get_short_name(self):
        """Retorna el nombre corto del usuario"""
        return self.nombre
    
    def is_admin(self):
        """Verifica si el usuario es administrador"""
        return self.rol == 'admin'
    
    def get_active_license(self):
        """Retorna la licencia activa del usuario"""
        try:
            licenses = self.licenses.all()
            print(f"🔍 Usuario {self.get_full_name()} tiene {licenses.count()} licencias")
            for license in licenses:
                print(f"   - Licencia: {license.license_key}, Status: {license.status}")
            
            active_license = self.licenses.filter(status='active').first()
            if active_license:
                print(f"✅ Licencia activa encontrada: {active_license.license_key}")
            else:
                print(f"❌ No se encontró licencia activa para {self.get_full_name()}")
            
            return active_license
        except Exception as e:
            print(f"❌ Error en get_active_license: {e}")
            return None
    
    def get_formatted_license(self):
        """Retorna la licencia del usuario formateada"""
        if self.license_key and len(self.license_key) == 16:
            return f"{self.license_key[:4]}-{self.license_key[4:8]}-{self.license_key[8:12]}-{self.license_key[12:16]}"
        return self.license_key


class Cajero(models.Model):
    """Modelo para cajeros creados por administradores"""
    
    ESTADO_CHOICES = [
        ('activo', 'Activo'),
        ('inactivo', 'Inactivo'),
        ('suspendido', 'Suspendido'),
    ]
    
    TURNO_CHOICES = [
        ('matutino', 'Matutino'),
        ('vespertino', 'Vespertino'),
        ('nocturno', 'Nocturno'),
        ('mixto', 'Mixto'),
    ]
    
    TIPO_TIENDA_CHOICES = [
        ('farmacia', 'Farmacia'),
        ('abarrotes', 'Abarrotes'),
        ('general', 'General'),
    ]
    
    cajero_id = models.AutoField(primary_key=True)
    codigo_cajero = models.CharField(max_length=20, unique=True, verbose_name="Código de Cajero")
    nombre = models.CharField(max_length=100, verbose_name="Nombre")
    apellido = models.CharField(max_length=100, verbose_name="Apellido")
    username = models.CharField(max_length=50, unique=True, blank=True, null=True, verbose_name="Nombre de Usuario")
    correo = models.EmailField(max_length=150, unique=True, verbose_name="Correo Electrónico")
    telefono = models.CharField(max_length=20, blank=True, null=True, verbose_name="Teléfono")
    direccion = models.TextField(blank=True, null=True, verbose_name="Dirección")
    fecha_nacimiento = models.DateField(blank=True, null=True, verbose_name="Fecha de Nacimiento")
    tipo_tienda = models.CharField(
        max_length=20, 
        choices=[
            ('farmacia', 'Farmacia'),
            ('abarrotes', 'Abarrotes'),
            ('general', 'General')
        ], 
        default='general', 
        verbose_name="Tipo de Tienda"
    )
    turno = models.CharField(max_length=20, choices=TURNO_CHOICES, default='mixto', verbose_name="Turno")
    estado = models.CharField(max_length=20, choices=ESTADO_CHOICES, default='activo', verbose_name="Estado")
    salario_base = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True, verbose_name="Salario Base")
    fecha_contratacion = models.DateField(default=timezone.now, verbose_name="Fecha de Contratación")
    fecha_creacion = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Creación")
    creado_por = models.ForeignKey(Users, on_delete=models.CASCADE, related_name='cajeros_creados', verbose_name="Creado por")
    notas = models.TextField(blank=True, null=True, verbose_name="Notas Adicionales")
    
    class Meta:
        db_table = 'users_cajero'
        verbose_name = 'Cajero'
        verbose_name_plural = 'Cajeros'
        ordering = ['-fecha_creacion']
    
    def __str__(self):
        return f"{self.codigo_cajero} - {self.nombre} {self.apellido}"
    
    def get_full_name(self):
        """Retorna el nombre completo del cajero"""
        return f"{self.nombre} {self.apellido}".strip()
    
    def is_active(self):
        """Verifica si el cajero está activo"""
        return self.estado == 'activo'
    
    def get_creador(self):
        """Retorna el nombre del administrador que creó el cajero"""
        return self.creado_por.get_full_name()
