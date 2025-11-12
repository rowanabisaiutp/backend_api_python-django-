from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.utils import timezone
import sys
import os

# Agregar el directorio src al path para importar utils
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))
from utils.license_generator import LicenseGenerator
from .models import Cajero

User = get_user_model()

class UserLoginForm(forms.Form):
    """Formulario de login para usuarios"""
    
    username = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Usuario o correo electrónico'
        }),
        label='Usuario'
    )
    
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Contraseña'
        }),
        label='Contraseña'
    )
    
    def clean_username(self):
        username = self.cleaned_data.get('username')
        if not username:
            raise ValidationError('El usuario es requerido.')
        return username
    
    def clean_password(self):
        password = self.cleaned_data.get('password')
        if not password:
            raise ValidationError('La contraseña es requerida.')
        return password

class AdminRegistrationForm(UserCreationForm):
    """Formulario de registro para administradores"""
    
    nombre = forms.CharField(
        max_length=100,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Nombre'
        }),
        label='Nombre'
    )
    
    apellido = forms.CharField(
        max_length=100,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Apellido'
        }),
        label='Apellido'
    )
    
    correo = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'correo@ejemplo.com'
        }),
        label='Correo Electrónico'
    )
    
    password1 = forms.CharField(
        required=False,
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Contraseña'
        }),
        label='Contraseña'
    )
    
    password2 = forms.CharField(
        required=False,
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Confirmar Contraseña'
        }),
        label='Confirmar Contraseña'
    )
    
    # Campos de configuración de tienda
    tipo_tienda = forms.ChoiceField(
        choices=[
            ('farmacia', 'Farmacia'),
            ('abarrotes', 'Abarrotes'),
            ('general', 'General')
        ],
        widget=forms.Select(attrs={
            'class': 'form-control'
        }),
        label='Tipo de Tienda',
        initial='general'
    )
    
    nombre_tienda = forms.CharField(
        max_length=200,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Nombre de la tienda'
        }),
        label='Nombre de Tienda'
    )
    
    telefono_tienda = forms.CharField(
        max_length=20,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Teléfono de la tienda'
        }),
        label='Teléfono'
    )
    
    direccion_tienda = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': 'Dirección completa'
        }),
        label='Dirección'
    )
    
    rfc_tienda = forms.CharField(
        max_length=13,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'RFC de la tienda'
        }),
        label='RFC'
    )
    
    clave_interior = forms.CharField(
        max_length=20,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Clave Interior'
        }),
        label='Clave Interior'
    )
    
    codigo_postal = forms.CharField(
        max_length=10,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Código Postal'
        }),
        label='Código Postal'
    )
    
    class Meta:
        model = User
        fields = ('nombre', 'apellido', 'correo', 'password1', 'password2', 
                  'tipo_tienda', 'nombre_tienda', 'telefono_tienda', 'direccion_tienda',
                  'rfc_tienda', 'clave_interior', 'codigo_postal')
    
    def save(self, commit=True):
        user = super().save(commit=False)
        
        # Campos personalizados (obligatorios)
        user.nombre = self.cleaned_data['nombre']
        user.apellido = self.cleaned_data['apellido']
        user.correo = self.cleaned_data['correo']
        user.rol = self.cleaned_data.get('rol', 'admin')  # Establecer como admin por defecto
        
        # Contraseña opcional
        password1 = self.cleaned_data.get('password1')
        if password1:
            user.password_hash = password1
            # Si hay contraseña, también debemos setearla en Django
            user.set_password(password1)
        else:
            # Si no hay contraseña, generar una temporal
            temp_password = f"temp_{timezone.now().timestamp()}"
            user.password_hash = temp_password
            user.set_password(temp_password)
        
        # Campos de configuración de tienda
        user.tipo_tienda = self.cleaned_data.get('tipo_tienda', 'general')
        user.nombre_tienda = self.cleaned_data.get('nombre_tienda', '')
        user.telefono_tienda = self.cleaned_data.get('telefono_tienda', '')
        user.direccion_tienda = self.cleaned_data.get('direccion_tienda', '')
        user.rfc_tienda = self.cleaned_data.get('rfc_tienda', '')
        user.clave_interior = self.cleaned_data.get('clave_interior', '')
        user.codigo_postal = self.cleaned_data.get('codigo_postal', '')
        
        # Campos requeridos de Django User
        user.username = self.cleaned_data['correo']  # Usar email como username
        user.first_name = self.cleaned_data['nombre']  # Mapear nombre a first_name
        user.last_name = self.cleaned_data['apellido']  # Mapear apellido a last_name
        user.email = self.cleaned_data['correo']  # Mapear correo a email
        user.is_superuser = False  # No es superusuario
        user.is_staff = True  # Es staff (admin)
        user.is_active = True  # Usuario activo
        user.date_joined = timezone.now()  # Fecha de registro
        
        if commit:
            # Generar licencia automáticamente para el administrador
            try:
                # Generar licencia de 16 dígitos
                license_key = LicenseGenerator.generate_license()
                print(f"🔑 Licencia generada: {license_key}")
                
                # Asignar la licencia al usuario
                user.license_key = license_key
                
                # Guardar el usuario con la licencia
                user.save()
                print(f"✅ Usuario guardado con ID: {user.user_id} y licencia: {license_key}")
                print(f"📝 Licencia guardada en tabla Users. Se creará registro en tabla License cuando active su primer POS.")
                
            except Exception as e:
                print(f"❌ Error al generar licencia para {user.get_full_name()}: {e}")
                import traceback
                traceback.print_exc()
                # Guardar usuario sin licencia si hay error
                user.save()
        
        return user
    
    def clean_correo(self):
        correo = self.cleaned_data.get('correo')
        if correo and User.objects.filter(correo=correo).exists():
            raise ValidationError('Este correo electrónico ya está registrado.')
        return correo


class CajeroRegistrationForm(forms.ModelForm):
    """Formulario para registro de cajeros por administradores"""
    
    class Meta:
        model = Cajero
        fields = [
            'codigo_cajero', 'nombre', 'apellido', 'username', 'correo', 
            'telefono', 'direccion', 'fecha_nacimiento', 'tipo_tienda',
            'turno', 'estado', 'salario_base', 'fecha_contratacion', 'notas'
        ]
        widgets = {
            'codigo_cajero': forms.TextInput(attrs={
                'class': 'form-control', 
                'placeholder': 'Ej: CAJ001, CAJ002'
            }),
            'nombre': forms.TextInput(attrs={
                'class': 'form-control', 
                'placeholder': 'Nombre del cajero'
            }),
            'apellido': forms.TextInput(attrs={
                'class': 'form-control', 
                'placeholder': 'Apellido del cajero'
            }),
            'username': forms.TextInput(attrs={
                'class': 'form-control', 
                'placeholder': 'Nombre de usuario'
            }),
            'correo': forms.EmailInput(attrs={
                'class': 'form-control', 
                'placeholder': 'correo@ejemplo.com'
            }),
            'telefono': forms.TextInput(attrs={
                'class': 'form-control', 
                'placeholder': '+52 123 456 7890'
            }),
            'direccion': forms.Textarea(attrs={
                'class': 'form-control', 
                'rows': 3,
                'placeholder': 'Dirección completa del cajero'
            }),
            'fecha_nacimiento': forms.DateInput(attrs={
                'class': 'form-control', 
                'type': 'date'
            }),
            'tipo_tienda': forms.Select(attrs={
                'class': 'form-control'
            }),
            'turno': forms.Select(attrs={
                'class': 'form-control'
            }),
            'estado': forms.Select(attrs={
                'class': 'form-control'
            }),
            'salario_base': forms.NumberInput(attrs={
                'class': 'form-control', 
                'step': '0.01',
                'placeholder': '0.00'
            }),
            'fecha_contratacion': forms.DateInput(attrs={
                'class': 'form-control', 
                'type': 'date'
            }),
            'notas': forms.Textarea(attrs={
                'class': 'form-control', 
                'rows': 3,
                'placeholder': 'Notas adicionales sobre el cajero'
            }),
        }
        labels = {
            'codigo_cajero': 'Código de Cajero',
            'nombre': 'Nombre',
            'apellido': 'Apellido',
            'username': 'Nombre de Usuario',
            'correo': 'Correo Electrónico',
            'telefono': 'Teléfono',
            'direccion': 'Dirección',
            'fecha_nacimiento': 'Fecha de Nacimiento',
            'tipo_tienda': 'Tipo de Tienda',
            'turno': 'Turno',
            'estado': 'Estado',
            'salario_base': 'Salario Base',
            'fecha_contratacion': 'Fecha de Contratación',
            'notas': 'Notas Adicionales',
        }

    def __init__(self, *args, **kwargs):
        self.admin_user = kwargs.pop('admin_user', None)
        super().__init__(*args, **kwargs)
        
        # Establecer valores por defecto
        self.fields['estado'].initial = 'activo'
        self.fields['turno'].initial = 'mixto'
        self.fields['fecha_contratacion'].initial = timezone.now().date()

    def clean_codigo_cajero(self):
        codigo = self.cleaned_data.get('codigo_cajero')
        if codigo:
            # Verificar que el código no exista
            if Cajero.objects.filter(codigo_cajero=codigo).exists():
                raise ValidationError('Este código de cajero ya está en uso.')
            
            # Validar formato del código (opcional)
            if not codigo.isalnum():
                raise ValidationError('El código de cajero debe contener solo letras y números.')
        
        return codigo

    def clean_correo(self):
        correo = self.cleaned_data.get('correo')
        if correo:
            # Verificar que el correo no exista en Cajeros
            if Cajero.objects.filter(correo=correo).exists():
                raise ValidationError('Este correo electrónico ya está registrado para otro cajero.')
            
            # Verificar que el correo no exista en Users
            if User.objects.filter(correo=correo).exists():
                raise ValidationError('Este correo electrónico ya está registrado para otro usuario.')
        
        return correo

    def clean_fecha_nacimiento(self):
        fecha_nacimiento = self.cleaned_data.get('fecha_nacimiento')
        if fecha_nacimiento:
            # Verificar que la fecha no sea futura
            if fecha_nacimiento > timezone.now().date():
                raise ValidationError('La fecha de nacimiento no puede ser futura.')
            
            # Verificar edad mínima (18 años)
            edad = (timezone.now().date() - fecha_nacimiento).days // 365
            if edad < 18:
                raise ValidationError('El cajero debe ser mayor de 18 años.')
        
        return fecha_nacimiento

    def clean_salario_base(self):
        salario = self.cleaned_data.get('salario_base')
        if salario is not None and salario < 0:
            raise ValidationError('El salario base no puede ser negativo.')
        return salario

    def save(self, commit=True):
        cajero = super().save(commit=False)
        
        # Asignar el administrador que creó el cajero
        if self.admin_user:
            cajero.creado_por = self.admin_user
        
        if commit:
            cajero.save()
            print(f"✅ Cajero {cajero.get_full_name()} creado exitosamente por {cajero.get_creador()}")
        
        return cajero
