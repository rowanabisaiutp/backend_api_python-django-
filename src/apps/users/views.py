from django.http import JsonResponse
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.utils import timezone
from datetime import timedelta
from .forms import AdminRegistrationForm, CajeroRegistrationForm, UserLoginForm
from django.contrib.auth import get_user_model
import json
from src.apps.license.models import License # Added for activate_pos
from .models import Cajero
from src.utils.jwt_utils import JWTManager

User = get_user_model()

@csrf_exempt
@require_http_methods(["POST", "OPTIONS"])
def user_login(request):
    """API para el login de usuarios con JWT"""
    if request.method == "OPTIONS":
        # Manejar preflight de CORS
        return JsonResponse({'success': True}, status=200)
    
    try:
        data = json.loads(request.body)
        form = UserLoginForm(data)
        
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            
            # Autenticar usuario
            user = authenticate(request, username=username, password=password)
            
            if user is not None:
                if user.is_active:
                    # Generar tokens JWT
                    tokens = JWTManager.generate_tokens(user)
                    
                    # Actualizar último login
                    user.ultimo_login = timezone.now()
                    user.save(update_fields=['ultimo_login'])
                    
                    return JsonResponse({
                        'success': True,
                        'message': f'¡Bienvenido {user.get_full_name()}!',
                        'tokens': {
                            'access': tokens['access'],
                            'refresh': tokens['refresh'],
                            'access_expires': tokens['access_expires'],
                            'refresh_expires': tokens['refresh_expires']
                        },
                        'user': {
                            'id': user.user_id,
                            'username': user.username,
                            'email': user.correo,
                            'full_name': user.get_full_name(),
                            'rol': user.rol,
                            'is_admin': user.is_admin(),
                            'is_active': user.is_active,
                            'last_login': user.ultimo_login.isoformat() if user.ultimo_login else None
                        }
                    })
                else:
                    return JsonResponse({
                        'success': False,
                        'error': 'Su cuenta está desactivada. Contacte al administrador.',
                        'code': 'USER_INACTIVE'
                    }, status=403)
            else:
                return JsonResponse({
                    'success': False,
                    'error': 'Credenciales inválidas. Verifique su usuario y contraseña.',
                    'code': 'INVALID_CREDENTIALS'
                }, status=401)
        else:
            return JsonResponse({
                'success': False,
                'errors': form.errors,
                'code': 'VALIDATION_ERROR'
            }, status=400)
            
    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'error': 'Datos JSON inválidos',
            'code': 'INVALID_JSON'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e),
            'code': 'SERVER_ERROR'
        }, status=500)

@csrf_exempt
@require_http_methods(["POST", "OPTIONS"])
def user_logout(request):
    """API para cerrar sesión de usuarios con JWT"""
    if request.method == "OPTIONS":
        return JsonResponse({'success': True}, status=200)
    
    try:
        # Obtener el token del header Authorization
        auth_header = request.META.get('HTTP_AUTHORIZATION', '')
        
        if not auth_header or not auth_header.startswith('Bearer '):
            return JsonResponse({
                'success': False,
                'error': 'Token de autorización requerido',
                'code': 'MISSING_TOKEN'
            }, status=401)
        
        # Extraer el token
        token = auth_header.split(' ')[1]
        
        try:
            # Obtener usuario del token
            user = JWTManager.get_user_from_token(token)
            user_name = user.get_full_name()
            
            # Blacklistear el token
            JWTManager.blacklist_token(token)
            
            return JsonResponse({
                'success': True,
                'message': f'¡Hasta luego {user_name}! Sesión cerrada exitosamente.',
                'code': 'LOGOUT_SUCCESS'
            })
            
        except Exception as e:
            return JsonResponse({
                'success': False,
                'error': f'Error al cerrar sesión: {str(e)}',
                'code': 'LOGOUT_ERROR'
            }, status=400)
            
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e),
            'code': 'SERVER_ERROR'
        }, status=500)

@csrf_exempt
@require_http_methods(["POST", "OPTIONS"])
def refresh_token(request):
    """API para renovar tokens JWT"""
    if request.method == "OPTIONS":
        return JsonResponse({'success': True}, status=200)
    
    try:
        data = json.loads(request.body)
        refresh_token = data.get('refresh')
        
        if not refresh_token:
            return JsonResponse({
                'success': False,
                'error': 'Token de refresh requerido',
                'code': 'MISSING_REFRESH_TOKEN'
            }, status=400)
        
        try:
            # Verificar el refresh token
            payload = JWTManager.verify_token(refresh_token)
            user_id = payload.get('user_id')
            
            if not user_id:
                return JsonResponse({
                    'success': False,
                    'error': 'Token de refresh inválido',
                    'code': 'INVALID_REFRESH_TOKEN'
                }, status=401)
            
            # Obtener usuario
            user = User.objects.get(user_id=user_id)
            
            if not user.is_active:
                return JsonResponse({
                    'success': False,
                    'error': 'Usuario inactivo',
                    'code': 'USER_INACTIVE'
                }, status=403)
            
            # Generar nuevos tokens
            tokens = JWTManager.generate_tokens(user)
            
            # Blacklistear el refresh token anterior
            JWTManager.blacklist_token(refresh_token)
            
            return JsonResponse({
                'success': True,
                'message': 'Tokens renovados exitosamente',
                'tokens': {
                    'access': tokens['access'],
                    'refresh': tokens['refresh'],
                    'access_expires': tokens['access_expires'],
                    'refresh_expires': tokens['refresh_expires']
                },
                'user': {
                    'id': user.user_id,
                    'username': user.username,
                    'email': user.correo,
                    'full_name': user.get_full_name(),
                    'rol': user.rol,
                    'is_admin': user.is_admin()
                }
            })
            
        except User.DoesNotExist:
            return JsonResponse({
                'success': False,
                'error': 'Usuario no encontrado',
                'code': 'USER_NOT_FOUND'
            }, status=404)
        except Exception as e:
            return JsonResponse({
                'success': False,
                'error': f'Error renovando tokens: {str(e)}',
                'code': 'REFRESH_ERROR'
            }, status=401)
            
    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'error': 'Datos JSON inválidos',
            'code': 'INVALID_JSON'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e),
            'code': 'SERVER_ERROR'
        }, status=500)

@csrf_exempt
@require_http_methods(["POST", "OPTIONS"])
def admin_register(request):
    """API para el registro de administradores"""
    if request.method == "OPTIONS":
        return JsonResponse({'success': True}, status=200)
    
    try:
        data = json.loads(request.body)
        form = AdminRegistrationForm(data)
        
        if form.is_valid():
            user = form.save()
            login(request, user)
            
            # Obtener la licencia del usuario
            try:
                print(f"🔍 Licencia del usuario {user.get_full_name()}: {user.license_key}")
                print(f"🔍 Licencia formateada: {user.get_formatted_license()}")
            except Exception as e:
                print(f"❌ Error al obtener licencia del usuario: {e}")
            
            return JsonResponse({
                'success': True,
                'message': f'¡Administrador {user.get_full_name()} registrado exitosamente! Se ha generado automáticamente una licencia para su cuenta.',
                'user': {
                    'id': user.user_id,
                    'username': user.username,
                    'email': user.correo,
                    'full_name': user.get_full_name(),
                    'is_admin': user.is_admin(),
                    'rol': user.rol,
                    # Configuración de tienda
                    'tipo_tienda': user.tipo_tienda,
                    'nombre_tienda': user.nombre_tienda,
                    'telefono_tienda': user.telefono_tienda,
                    'direccion_tienda': user.direccion_tienda,
                    'rfc_tienda': user.rfc_tienda,
                    'clave_interior': user.clave_interior,
                    'codigo_postal': user.codigo_postal
                },
                'license': {
                    'license_key': user.license_key,
                    'formatted_license': user.get_formatted_license(),
                    'status': 'active',
                    'expires_at': (timezone.now() + timedelta(days=365)).isoformat()
                } if user.license_key else None
            })
        else:
            return JsonResponse({
                'success': False,
                'errors': form.errors
            }, status=400)
            
    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'error': 'Datos JSON inválidos'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)

@login_required
@require_http_methods(["GET"])
def admin_profile(request):
    """API para obtener el perfil del administrador"""
    try:
        user = request.user
        active_license = user.get_active_license()

        return JsonResponse({
            'success': True,
            'user': {
                'id': user.user_id,
                'username': user.username,
                'email': user.correo,
                'full_name': user.get_full_name(),
                'is_admin': user.is_admin(),
                'rol': user.rol,
                'date_joined': user.fecha_registro.isoformat(),
                'last_login': user.ultimo_login.isoformat() if user.ultimo_login else None,
                # Configuración de tienda
                'tipo_tienda': user.tipo_tienda,
                'nombre_tienda': user.nombre_tienda,
                'telefono_tienda': user.telefono_tienda,
                'direccion_tienda': user.direccion_tienda,
                'rfc_tienda': user.rfc_tienda,
                'clave_interior': user.clave_interior,
                'codigo_postal': user.codigo_postal,
                'license_key': user.license_key,
                'formatted_license': user.get_formatted_license()
            },
            'active_license': {
                'license_key': active_license.license_key if active_license else None,
                'is_active': active_license.is_active if active_license else False,
                'expires_at': active_license.expires_at.isoformat() if active_license and active_license.expires_at else None
            } if active_license else None
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)

@csrf_exempt
@require_http_methods(["POST"])
def test_license_generation(request):
    """Endpoint de prueba para generar licencias"""
    try:
        from src.apps.license.models import License
        from utils.license_generator import LicenseGenerator
        from django.utils import timezone
        from datetime import timedelta
        
        # Obtener el último usuario registrado
        user = User.objects.last()
        if not user:
            return JsonResponse({
                'success': False,
                'error': 'No hay usuarios registrados'
            }, status=400)
        
        print(f"🔍 Usuario encontrado: {user.get_full_name()} (ID: {user.user_id})")
        
        # Generar licencia
        license_key = LicenseGenerator.generate_license()
        print(f"🔍 Licencia generada: {license_key}")
        
        # Crear licencia
        license_obj = License.objects.create(
            license_key=license_key,
            user=user,
            status='active',
            expires_at=timezone.now() + timedelta(days=365)
        )
        
        print(f"✅ Licencia creada: {license_obj.id}")
        
        # Verificar relación
        user_licenses = user.licenses.all()
        print(f"🔍 Usuario tiene {user_licenses.count()} licencias")
        
        return JsonResponse({
            'success': True,
            'user': {
                'id': user.user_id,
                'name': user.get_full_name()
            },
            'license': {
                'id': license_obj.id,
                'key': license_obj.license_key,
                'formatted': license_obj.formatted_license,
                'status': license_obj.status
            },
            'user_licenses_count': user_licenses.count()
        })
        
    except Exception as e:
        print(f"❌ Error en test_license_generation: {e}")
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)

@csrf_exempt
@require_http_methods(["GET", "OPTIONS"])
def verify_license(request):
    """API para verificar si una licencia existe (solo verificación, no activa)"""
    if request.method == "OPTIONS":
        return JsonResponse({'success': True}, status=200)
    
    try:
        # Obtener license_key de los query parameters
        license_key_raw = request.GET.get('license_key', '')
        
        if not license_key_raw:
            return JsonResponse({
                'success': False,
                'error': 'License key es requerida',
                'exists': False
            }, status=400)
        
        # Limpiar la licencia de guiones
        license_key_clean = license_key_raw.replace('-', '')
        
        # Buscar usuario por licencia
        try:
            user = User.objects.get(license_key=license_key_clean)
            
            # Verificar si ya existe registro en tabla License
            from src.apps.license.models import License
            existing_license = License.objects.filter(license_key=license_key_clean).first()
            
            return JsonResponse({
                'success': True,
                'exists': True,
                'is_activated': existing_license is not None,
                'license_key': user.license_key,
                'formatted_license': user.get_formatted_license(),
                'user': {
                    'id': user.user_id,
                    'name': user.get_full_name(),
                    'email': user.correo
                }
            })
        except User.DoesNotExist:
            return JsonResponse({
                'success': True,
                'exists': False,
                'is_activated': False,
                'error': 'Licencia no válida'
            }, status=404)
        
    except Exception as e:
        print(f"❌ Error al verificar licencia: {e}")
        return JsonResponse({
            'success': False,
            'error': str(e),
            'exists': False
        }, status=500)


@csrf_exempt
@require_http_methods(["POST", "OPTIONS"])
def activate_pos(request):
    """API para activar POS con licencia"""
    if request.method == "OPTIONS":
        return JsonResponse({'success': True}, status=200)
    
    try:
        data = json.loads(request.body)
        license_key_raw = data.get('license_key', '')
        
        if not license_key_raw:
            return JsonResponse({
                'success': False,
                'error': 'License key es requerida'
            }, status=400)
        
        # Limpiar la licencia de guiones
        license_key_clean = license_key_raw.replace('-', '')
        
        # Buscar usuario por licencia
        try:
            user = User.objects.get(license_key=license_key_clean)
        except User.DoesNotExist:
            return JsonResponse({
                'success': False,
                'error': 'Licencia no válida'
            }, status=404)
        
        # Verificar si ya existe registro en tabla License
        from src.apps.license.models import License
        existing_license = License.objects.filter(license_key=license_key_clean).first()
        
        if existing_license:
            return JsonResponse({
                'success': True,
                'message': 'POS ya activado anteriormente',
                'user': {
                    'id': user.user_id,
                    'name': user.get_full_name(),
                    'email': user.correo
                },
                'license': {
                    'license_key': existing_license.license_key,
                    'formatted_license': existing_license.formatted_license,
                    'status': existing_license.status,
                    'activated_at': existing_license.generated_at.isoformat(),
                    'expires_at': existing_license.expires_at.isoformat() if existing_license.expires_at else None
                }
            })
        
        # Crear registro en tabla License (primera activación)
        license_obj = License.objects.create(
            license_key=license_key_clean,
            user=user,
            status='active',
            expires_at=timezone.now() + timedelta(days=365)  # Expira en 1 año
        )
        
        print(f"✅ POS activado para {user.get_full_name()}: {license_obj.formatted_license}")
        
        return JsonResponse({
            'success': True,
            'message': 'POS activado exitosamente',
            'user': {
                'id': user.user_id,
                'name': user.get_full_name(),
                'email': user.correo
            },
            'license': {
                'license_key': license_obj.license_key,
                'formatted_license': license_obj.formatted_license,
                'status': license_obj.status,
                'activated_at': license_obj.generated_at.isoformat(),
                'expires_at': license_obj.expires_at.isoformat() if license_obj.expires_at else None
            }
        })
        
    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'error': 'Datos JSON inválidos'
        }, status=400)
    except Exception as e:
        print(f"❌ Error al activar POS: {e}")
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


@csrf_exempt
@require_http_methods(["POST", "OPTIONS"])
def create_cajero(request):
    """API para crear cajeros por administradores"""
    if request.method == "OPTIONS":
        return JsonResponse({'success': True}, status=200)
    
    try:
        data = json.loads(request.body)
        
        # Verificar autenticación JWT
        auth_header = request.META.get('HTTP_AUTHORIZATION', '')
        if not auth_header or not auth_header.startswith('Bearer '):
            return JsonResponse({
                'success': False,
                'error': 'Token de autorización requerido',
                'code': 'MISSING_TOKEN'
            }, status=401)
        
        token = auth_header.split(' ')[1]
        user = JWTManager.get_user_from_token(token)
        
        if not user.is_admin():
            return JsonResponse({
                'success': False,
                'error': 'Solo los administradores pueden crear cajeros',
                'code': 'NOT_ADMIN'
            }, status=403)
        
        # Crear formulario con el usuario admin
        form = CajeroRegistrationForm(data, admin_user=user)
        
        if form.is_valid():
            cajero = form.save()
            
            # Preparar datos para respuesta
            fecha_nacimiento = None
            if cajero.fecha_nacimiento:
                if isinstance(cajero.fecha_nacimiento, str):
                    fecha_nacimiento = cajero.fecha_nacimiento
                else:
                    fecha_nacimiento = cajero.fecha_nacimiento.isoformat()
            
            fecha_contratacion = None
            if cajero.fecha_contratacion:
                if isinstance(cajero.fecha_contratacion, str):
                    fecha_contratacion = cajero.fecha_contratacion
                else:
                    fecha_contratacion = cajero.fecha_contratacion.isoformat()
            
            fecha_creacion = None
            if cajero.fecha_creacion:
                if isinstance(cajero.fecha_creacion, str):
                    fecha_creacion = cajero.fecha_creacion
                else:
                    fecha_creacion = cajero.fecha_creacion.isoformat()
            
            return JsonResponse({
                'success': True,
                'message': f'¡Cajero {cajero.get_full_name()} creado exitosamente!',
                'cajero': {
                    'id': cajero.cajero_id,
                    'codigo_cajero': cajero.codigo_cajero,
                    'nombre': cajero.nombre,
                    'apellido': cajero.apellido,
                    'username': cajero.username,
                    'full_name': cajero.get_full_name(),
                    'correo': cajero.correo,
                    'telefono': cajero.telefono,
                    'direccion': cajero.direccion,
                    'fecha_nacimiento': fecha_nacimiento,
                    'tipo_tienda': cajero.tipo_tienda,
                    'turno': cajero.turno,
                    'estado': cajero.estado,
                    'salario_base': float(cajero.salario_base) if cajero.salario_base else None,
                    'fecha_contratacion': fecha_contratacion,
                    'fecha_creacion': fecha_creacion,
                    'creado_por': cajero.get_creador(),
                    'notas': cajero.notas,
                    'is_active': cajero.is_active()
                }
            })
        else:
            return JsonResponse({
                'success': False,
                'errors': form.errors
            }, status=400)

    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'error': 'Datos JSON inválidos'
        }, status=400)
    except Exception as e:
        print(f"❌ Error al crear cajero: {e}")
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


@csrf_exempt
@require_http_methods(["GET", "OPTIONS"])
def list_cajeros(request):
    """API para listar todos los cajeros"""
    if request.method == "OPTIONS":
        return JsonResponse({'success': True}, status=200)
    
    try:
        # Verificar autenticación JWT
        auth_header = request.META.get('HTTP_AUTHORIZATION', '')
        if not auth_header or not auth_header.startswith('Bearer '):
            return JsonResponse({
                'success': False,
                'error': 'Token de autorización requerido',
                'code': 'MISSING_TOKEN'
            }, status=401)
        
        token = auth_header.split(' ')[1]
        user = JWTManager.get_user_from_token(token)
        
        if not user.is_admin():
            return JsonResponse({
                'success': False,
                'error': 'Solo los administradores pueden ver la lista de cajeros'
            }, status=403)
        
        cajeros = Cajero.objects.all().order_by('-fecha_creacion')
        
        cajeros_data = []
        for cajero in cajeros:
            cajeros_data.append({
                'id': cajero.cajero_id,
                'codigo_cajero': cajero.codigo_cajero,
                'nombre': cajero.nombre,
                'apellido': cajero.apellido,
                'username': cajero.username,
                'full_name': cajero.get_full_name(),
                'correo': cajero.correo,
                'telefono': cajero.telefono,
                'tipo_tienda': cajero.tipo_tienda,
                'turno': cajero.turno,
                'estado': cajero.estado,
                'salario_base': float(cajero.salario_base) if cajero.salario_base else None,
                'fecha_contratacion': cajero.fecha_contratacion.isoformat(),
                'fecha_creacion': cajero.fecha_creacion.isoformat(),
                'creado_por': cajero.get_creador(),
                'is_active': cajero.is_active()
            })
        
        return JsonResponse({
            'success': True,
            'message': f'Se encontraron {len(cajeros_data)} cajeros',
            'cajeros': cajeros_data,
            'total': len(cajeros_data)
        })

    except Exception as e:
        print(f"❌ Error al listar cajeros: {e}")
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


@csrf_exempt
@require_http_methods(["GET", "OPTIONS"])
def get_my_cajeros(request):
    """API para obtener cajeros creados por el admin logueado"""
    if request.method == "OPTIONS":
        return JsonResponse({'success': True}, status=200)
    
    try:
        # Verificar autenticación JWT
        auth_header = request.META.get('HTTP_AUTHORIZATION', '')
        if not auth_header or not auth_header.startswith('Bearer '):
            return JsonResponse({
                'success': False,
                'error': 'Token de autorización requerido',
                'code': 'MISSING_TOKEN'
            }, status=401)
        
        token = auth_header.split(' ')[1]
        current_user = JWTManager.get_user_from_token(token)
        
        if not current_user.is_admin():
            return JsonResponse({
                'success': False,
                'error': 'Solo los administradores pueden ver sus cajeros',
                'code': 'NOT_ADMIN'
            }, status=403)
        
        # Filtrar cajeros creados por el admin actual
        cajeros = Cajero.objects.filter(creado_por=current_user).order_by('-fecha_creacion')
        
        cajeros_data = []
        for cajero in cajeros:
            # Preparar fechas
            fecha_nacimiento = None
            if cajero.fecha_nacimiento:
                if isinstance(cajero.fecha_nacimiento, str):
                    fecha_nacimiento = cajero.fecha_nacimiento
                else:
                    fecha_nacimiento = cajero.fecha_nacimiento.isoformat()
            
            fecha_contratacion = None
            if cajero.fecha_contratacion:
                if isinstance(cajero.fecha_contratacion, str):
                    fecha_contratacion = cajero.fecha_contratacion
                else:
                    fecha_contratacion = cajero.fecha_contratacion.isoformat()
            
            fecha_creacion = None
            if cajero.fecha_creacion:
                if isinstance(cajero.fecha_creacion, str):
                    fecha_creacion = cajero.fecha_creacion
                else:
                    fecha_creacion = cajero.fecha_creacion.isoformat()
            
            cajeros_data.append({
                'id': cajero.cajero_id,
                'codigo_cajero': cajero.codigo_cajero,
                'nombre': cajero.nombre,
                'apellido': cajero.apellido,
                'username': cajero.username,
                'full_name': cajero.get_full_name(),
                'correo': cajero.correo,
                'telefono': cajero.telefono,
                'direccion': cajero.direccion,
                'fecha_nacimiento': fecha_nacimiento,
                'tipo_tienda': cajero.tipo_tienda,
                'turno': cajero.turno,
                'estado': cajero.estado,
                'salario_base': float(cajero.salario_base) if cajero.salario_base else None,
                'fecha_contratacion': fecha_contratacion,
                'fecha_creacion': fecha_creacion,
                'creado_por': cajero.get_creador(),
                'notas': cajero.notas,
                'is_active': cajero.is_active()
            })
        
        return JsonResponse({
            'success': True,
            'message': f'Se encontraron {len(cajeros_data)} cajeros creados por {current_user.get_full_name()}',
            'admin': {
                'id': current_user.user_id,
                'username': current_user.username,
                'full_name': current_user.get_full_name()
            },
            'cajeros': cajeros_data,
            'total': len(cajeros_data),
            'consultado_en': timezone.now().isoformat()
        })

    except Exception as e:
        print(f"❌ Error al obtener cajeros del admin: {e}")
        return JsonResponse({
            'success': False,
            'error': str(e),
            'code': 'SERVER_ERROR'
        }, status=500)


@csrf_exempt
@require_http_methods(["GET", "OPTIONS"])
def get_cajero(request, cajero_id):
    """API para obtener detalles de un cajero específico"""
    if request.method == "OPTIONS":
        return JsonResponse({'success': True}, status=200)
    
    try:
        # Verificar autenticación JWT
        auth_header = request.META.get('HTTP_AUTHORIZATION', '')
        if not auth_header or not auth_header.startswith('Bearer '):
            return JsonResponse({
                'success': False,
                'error': 'Token de autorización requerido',
                'code': 'MISSING_TOKEN'
            }, status=401)
        
        token = auth_header.split(' ')[1]
        user = JWTManager.get_user_from_token(token)
        
        if not user.is_admin():
            return JsonResponse({
                'success': False,
                'error': 'Solo los administradores pueden ver detalles de cajeros'
            }, status=403)
        
        try:
            cajero = Cajero.objects.get(cajero_id=cajero_id)
        except Cajero.DoesNotExist:
            return JsonResponse({
                'success': False,
                'error': 'Cajero no encontrado'
            }, status=404)
        
        # Preparar datos para respuesta
        fecha_nacimiento = None
        if cajero.fecha_nacimiento:
            if isinstance(cajero.fecha_nacimiento, str):
                fecha_nacimiento = cajero.fecha_nacimiento
            else:
                fecha_nacimiento = cajero.fecha_nacimiento.isoformat()
        
        fecha_contratacion = None
        if cajero.fecha_contratacion:
            if isinstance(cajero.fecha_contratacion, str):
                fecha_contratacion = cajero.fecha_contratacion
            else:
                fecha_contratacion = cajero.fecha_contratacion.isoformat()
        
        fecha_creacion = None
        if cajero.fecha_creacion:
            if isinstance(cajero.fecha_creacion, str):
                fecha_creacion = cajero.fecha_creacion
            else:
                fecha_creacion = cajero.fecha_creacion.isoformat()
        
        return JsonResponse({
            'success': True,
            'cajero': {
                'id': cajero.cajero_id,
                'codigo_cajero': cajero.codigo_cajero,
                'nombre': cajero.nombre,
                'apellido': cajero.apellido,
                'username': cajero.username,
                'full_name': cajero.get_full_name(),
                'correo': cajero.correo,
                'telefono': cajero.telefono,
                'direccion': cajero.direccion,
                'fecha_nacimiento': fecha_nacimiento,
                'tipo_tienda': cajero.tipo_tienda,
                'turno': cajero.turno,
                'estado': cajero.estado,
                'salario_base': float(cajero.salario_base) if cajero.salario_base else None,
                'fecha_contratacion': fecha_contratacion,
                'fecha_creacion': fecha_creacion,
                'creado_por': cajero.get_creador(),
                'notas': cajero.notas,
                'is_active': cajero.is_active()
            }
        })

    except Exception as e:
        print(f"❌ Error al obtener cajero: {e}")
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


@csrf_exempt
@require_http_methods(["PUT", "PATCH", "OPTIONS"])
def update_cajero(request, cajero_id):
    """API para actualizar un cajero"""
    if request.method == "OPTIONS":
        return JsonResponse({'success': True}, status=200)
    
    try:
        # Verificar que el usuario esté autenticado y sea admin
        auth_header = request.META.get('HTTP_AUTHORIZATION', '')
        if not auth_header or not auth_header.startswith('Bearer '):
            return JsonResponse({
                'success': False,
                'error': 'Token de autorización requerido',
                'code': 'MISSING_TOKEN'
            }, status=401)
        
        token = auth_header.split(' ')[1]
        user = JWTManager.get_user_from_token(token)
        
        if not user.is_admin():
            return JsonResponse({
                'success': False,
                'error': 'Solo los administradores pueden actualizar cajeros',
                'code': 'NOT_ADMIN'
            }, status=403)
        
        # Obtener el cajero
        try:
            cajero = Cajero.objects.get(cajero_id=cajero_id)
        except Cajero.DoesNotExist:
            return JsonResponse({
                'success': False,
                'error': 'Cajero no encontrado',
                'code': 'CAJERO_NOT_FOUND'
            }, status=404)
        
        # Cargar datos
        data = json.loads(request.body)
        
        # Actualizar campos permitidos
        updatable_fields = [
            'nombre', 'apellido', 'correo', 'telefono', 'direccion',
            'fecha_nacimiento', 'tipo_tienda', 'turno', 'estado', 'salario_base',
            'fecha_contratacion', 'notas', 'username'
        ]
        
        for field in updatable_fields:
            if field in data:
                setattr(cajero, field, data[field])
        
        # Validar tipo_tienda si se proporciona
        if 'tipo_tienda' in data:
            tipos_validos = ['general', 'farmacia', 'abarrotes']
            if data['tipo_tienda'] not in tipos_validos:
                return JsonResponse({
                    'success': False,
                    'error': f'El tipo de tienda debe ser uno de: {", ".join(tipos_validos)}',
                    'code': 'INVALID_TIPO_TIENDA'
                }, status=400)
        
        # Validar si el correo cambió
        if 'correo' in data:
            if Cajero.objects.filter(correo=data['correo']).exclude(cajero_id=cajero_id).exists():
                return JsonResponse({
                    'success': False,
                    'error': 'Este correo electrónico ya está registrado para otro cajero',
                    'code': 'EMAIL_EXISTS'
                }, status=400)
        
        cajero.save()
        
        # Preparar datos para respuesta
        fecha_nacimiento = None
        if cajero.fecha_nacimiento:
            if isinstance(cajero.fecha_nacimiento, str):
                fecha_nacimiento = cajero.fecha_nacimiento
            else:
                fecha_nacimiento = cajero.fecha_nacimiento.isoformat()
        
        fecha_contratacion = None
        if cajero.fecha_contratacion:
            if isinstance(cajero.fecha_contratacion, str):
                fecha_contratacion = cajero.fecha_contratacion
            else:
                fecha_contratacion = cajero.fecha_contratacion.isoformat()
        
        fecha_creacion = None
        if cajero.fecha_creacion:
            if isinstance(cajero.fecha_creacion, str):
                fecha_creacion = cajero.fecha_creacion
            else:
                fecha_creacion = cajero.fecha_creacion.isoformat()
        
        return JsonResponse({
            'success': True,
            'message': f'Cajero {cajero.get_full_name()} actualizado exitosamente',
            'cajero': {
                'id': cajero.cajero_id,
                'codigo_cajero': cajero.codigo_cajero,
                'nombre': cajero.nombre,
                'apellido': cajero.apellido,
                'username': cajero.username,
                'full_name': cajero.get_full_name(),
                'correo': cajero.correo,
                'telefono': cajero.telefono,
                'direccion': cajero.direccion,
                'fecha_nacimiento': fecha_nacimiento,
                'tipo_tienda': cajero.tipo_tienda,
                'turno': cajero.turno,
                'estado': cajero.estado,
                'salario_base': float(cajero.salario_base) if cajero.salario_base else None,
                'fecha_contratacion': fecha_contratacion,
                'fecha_creacion': fecha_creacion,
                'creado_por': cajero.get_creador(),
                'notas': cajero.notas,
                'is_active': cajero.is_active()
            }
        })

    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'error': 'Datos JSON inválidos',
            'code': 'INVALID_JSON'
        }, status=400)
    except Exception as e:
        print(f"❌ Error al actualizar cajero: {e}")
        return JsonResponse({
            'success': False,
            'error': str(e),
            'code': 'SERVER_ERROR'
        }, status=500)


@csrf_exempt
@require_http_methods(["DELETE", "OPTIONS"])
def delete_cajero(request, cajero_id):
    """API para eliminar un cajero"""
    if request.method == "OPTIONS":
        return JsonResponse({'success': True}, status=200)
    
    try:
        # Verificar que el usuario esté autenticado y sea admin
        auth_header = request.META.get('HTTP_AUTHORIZATION', '')
        if not auth_header or not auth_header.startswith('Bearer '):
            return JsonResponse({
                'success': False,
                'error': 'Token de autorización requerido',
                'code': 'MISSING_TOKEN'
            }, status=401)
        
        token = auth_header.split(' ')[1]
        user = JWTManager.get_user_from_token(token)
        
        if not user.is_admin():
            return JsonResponse({
                'success': False,
                'error': 'Solo los administradores pueden eliminar cajeros',
                'code': 'NOT_ADMIN'
            }, status=403)
        
        # Obtener el cajero
        try:
            cajero = Cajero.objects.get(cajero_id=cajero_id)
        except Cajero.DoesNotExist:
            return JsonResponse({
                'success': False,
                'error': 'Cajero no encontrado',
                'code': 'CAJERO_NOT_FOUND'
            }, status=404)
        
        # Guardar información antes de eliminar
        cajero_info = {
            'id': cajero.cajero_id,
            'codigo_cajero': cajero.codigo_cajero,
            'nombre': cajero.nombre,
            'apellido': cajero.apellido,
            'full_name': cajero.get_full_name()
        }
        
        # Eliminar el cajero
        cajero.delete()
        
        return JsonResponse({
            'success': True,
            'message': f'Cajero {cajero_info["full_name"]} eliminado exitosamente',
            'deleted_cajero': cajero_info
        })

    except Exception as e:
        print(f"❌ Error al eliminar cajero: {e}")
        return JsonResponse({
            'success': False,
            'error': str(e),
            'code': 'SERVER_ERROR'
        }, status=500)


@csrf_exempt
@require_http_methods(["GET", "OPTIONS"])
def list_users(request):
    """API para listar todos los usuarios (admin)"""
    if request.method == "OPTIONS":
        return JsonResponse({'success': True}, status=200)
    
    try:
        # Verificar autenticación JWT
        auth_header = request.META.get('HTTP_AUTHORIZATION', '')
        if not auth_header or not auth_header.startswith('Bearer '):
            return JsonResponse({
                'success': False,
                'error': 'Token de autorización requerido',
                'code': 'MISSING_TOKEN'
            }, status=401)
        
        token = auth_header.split(' ')[1]
        user = JWTManager.get_user_from_token(token)
        
        if not user.is_admin():
            return JsonResponse({
                'success': False,
                'error': 'Solo los administradores pueden ver la lista de usuarios',
                'code': 'NOT_ADMIN'
            }, status=403)
        
        users = User.objects.all().order_by('-fecha_registro')
        
        users_data = []
        for u in users:
            users_data.append({
                'id': u.user_id,
                'username': u.username,
                'nombre': u.nombre,
                'apellido': u.apellido,
                'full_name': u.get_full_name(),
                'correo': u.correo,
                'rol': u.rol,
                'is_admin': u.is_admin(),
                'activo': u.activo,
                'fecha_registro': u.fecha_registro.isoformat(),
                'ultimo_login': u.ultimo_login.isoformat() if u.ultimo_login else None,
                'license_key': u.license_key,
                'formatted_license': u.get_formatted_license(),
                # Configuración de tienda
                'tipo_tienda': u.tipo_tienda,
                'nombre_tienda': u.nombre_tienda,
                'telefono_tienda': u.telefono_tienda,
                'direccion_tienda': u.direccion_tienda,
                'rfc_tienda': u.rfc_tienda,
                'clave_interior': u.clave_interior,
                'codigo_postal': u.codigo_postal
            })
        
        return JsonResponse({
            'success': True,
            'message': f'Se encontraron {len(users_data)} usuarios',
            'users': users_data,
            'total': len(users_data)
        })

    except Exception as e:
        print(f"❌ Error al listar usuarios: {e}")
        return JsonResponse({
            'success': False,
            'error': str(e),
            'code': 'SERVER_ERROR'
        }, status=500)


@csrf_exempt
@require_http_methods(["GET", "OPTIONS"])
def get_user_by_id(request, user_id):
    """API para obtener detalles de un usuario específico por ID"""
    if request.method == "OPTIONS":
        return JsonResponse({'success': True}, status=200)
    
    try:
        # Verificar autenticación JWT
        auth_header = request.META.get('HTTP_AUTHORIZATION', '')
        if not auth_header or not auth_header.startswith('Bearer '):
            return JsonResponse({
                'success': False,
                'error': 'Token de autorización requerido',
                'code': 'MISSING_TOKEN'
            }, status=401)
        
        token = auth_header.split(' ')[1]
        current_user = JWTManager.get_user_from_token(token)
        
        if not current_user.is_admin():
            return JsonResponse({
                'success': False,
                'error': 'Solo los administradores pueden ver detalles de usuarios',
                'code': 'NOT_ADMIN'
            }, status=403)
        
        # Obtener el usuario
        try:
            user = User.objects.get(user_id=user_id)
        except User.DoesNotExist:
            return JsonResponse({
                'success': False,
                'error': 'Usuario no encontrado',
                'code': 'USER_NOT_FOUND'
            }, status=404)
        
        return JsonResponse({
            'success': True,
            'user': {
                'id': user.user_id,
                'username': user.username,
                'nombre': user.nombre,
                'apellido': user.apellido,
                'full_name': user.get_full_name(),
                'correo': user.correo,
                'rol': user.rol,
                'is_admin': user.is_admin(),
                'activo': user.activo,
                'fecha_registro': user.fecha_registro.isoformat(),
                'ultimo_login': user.ultimo_login.isoformat() if user.ultimo_login else None,
                'license_key': user.license_key,
                'formatted_license': user.get_formatted_license(),
                # Configuración de tienda
                'tipo_tienda': user.tipo_tienda,
                'nombre_tienda': user.nombre_tienda,
                'telefono_tienda': user.telefono_tienda,
                'direccion_tienda': user.direccion_tienda,
                'rfc_tienda': user.rfc_tienda,
                'clave_interior': user.clave_interior,
                'codigo_postal': user.codigo_postal,
                'consultado_por': current_user.get_full_name(),
                'consultado_en': timezone.now().isoformat()
            }
        })

    except Exception as e:
        print(f"❌ Error al obtener usuario: {e}")
        return JsonResponse({
            'success': False,
            'error': str(e),
            'code': 'SERVER_ERROR'
        }, status=500)


@csrf_exempt
@require_http_methods(["PUT", "PATCH", "OPTIONS"])
def update_user(request, user_id):
    """API para actualizar un usuario (admin)"""
    if request.method == "OPTIONS":
        return JsonResponse({'success': True}, status=200)
    
    try:
        # Verificar autenticación JWT
        auth_header = request.META.get('HTTP_AUTHORIZATION', '')
        if not auth_header or not auth_header.startswith('Bearer '):
            return JsonResponse({
                'success': False,
                'error': 'Token de autorización requerido',
                'code': 'MISSING_TOKEN'
            }, status=401)
        
        token = auth_header.split(' ')[1]
        current_user = JWTManager.get_user_from_token(token)
        
        if not current_user.is_admin():
            return JsonResponse({
                'success': False,
                'error': 'Solo los administradores pueden actualizar usuarios',
                'code': 'NOT_ADMIN'
            }, status=403)
        
        # Obtener el usuario
        try:
            user = User.objects.get(user_id=user_id)
        except User.DoesNotExist:
            return JsonResponse({
                'success': False,
                'error': 'Usuario no encontrado',
                'code': 'USER_NOT_FOUND'
            }, status=404)
        
        # Cargar datos
        data = json.loads(request.body)
        
        # Actualizar campos permitidos
        updatable_fields = [
            'nombre', 'apellido', 'correo', 'rol', 'activo', 
            'username', 'email', 'first_name', 'last_name',
            # Campos de configuración de tienda
            'tipo_tienda', 'nombre_tienda', 'telefono_tienda',
            'direccion_tienda', 'rfc_tienda', 'clave_interior', 'codigo_postal'
        ]
        
        for field in updatable_fields:
            if field in data:
                setattr(user, field, data[field])
        
        # Sincronizar campos relacionados
        if 'nombre' in data:
            user.first_name = data['nombre']
        if 'apellido' in data:
            user.last_name = data['apellido']
        if 'correo' in data:
            user.email = data['correo']
        
        # Validar si el correo cambió
        if 'correo' in data:
            if User.objects.filter(correo=data['correo']).exclude(user_id=user_id).exists():
                return JsonResponse({
                    'success': False,
                    'error': 'Este correo electrónico ya está registrado para otro usuario',
                    'code': 'EMAIL_EXISTS'
                }, status=400)
        
        user.save()
        
        return JsonResponse({
            'success': True,
            'message': f'Usuario {user.get_full_name()} actualizado exitosamente',
            'user': {
                'id': user.user_id,
                'username': user.username,
                'nombre': user.nombre,
                'apellido': user.apellido,
                'full_name': user.get_full_name(),
                'correo': user.correo,
                'rol': user.rol,
                'is_admin': user.is_admin(),
                'activo': user.activo,
                'fecha_registro': user.fecha_registro.isoformat(),
                'ultimo_login': user.ultimo_login.isoformat() if user.ultimo_login else None,
                'license_key': user.license_key,
                'formatted_license': user.get_formatted_license(),
                # Configuración de tienda
                'tipo_tienda': user.tipo_tienda,
                'nombre_tienda': user.nombre_tienda,
                'telefono_tienda': user.telefono_tienda,
                'direccion_tienda': user.direccion_tienda,
                'rfc_tienda': user.rfc_tienda,
                'clave_interior': user.clave_interior,
                'codigo_postal': user.codigo_postal
            }
        })

    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'error': 'Datos JSON inválidos',
            'code': 'INVALID_JSON'
        }, status=400)
    except Exception as e:
        print(f"❌ Error al actualizar usuario: {e}")
        return JsonResponse({
            'success': False,
            'error': str(e),
            'code': 'SERVER_ERROR'
        }, status=500)


@csrf_exempt
@require_http_methods(["DELETE", "OPTIONS"])
def delete_user(request, user_id):
    """API para eliminar un usuario (admin)"""
    if request.method == "OPTIONS":
        return JsonResponse({'success': True}, status=200)
    
    try:
        # Verificar autenticación JWT
        auth_header = request.META.get('HTTP_AUTHORIZATION', '')
        if not auth_header or not auth_header.startswith('Bearer '):
            return JsonResponse({
                'success': False,
                'error': 'Token de autorización requerido',
                'code': 'MISSING_TOKEN'
            }, status=401)
        
        token = auth_header.split(' ')[1]
        current_user = JWTManager.get_user_from_token(token)
        
        if not current_user.is_admin():
            return JsonResponse({
                'success': False,
                'error': 'Solo los administradores pueden eliminar usuarios',
                'code': 'NOT_ADMIN'
            }, status=403)
        
        # Evitar auto-eliminación
        if current_user.user_id == int(user_id):
            return JsonResponse({
                'success': False,
                'error': 'No puede eliminarse a sí mismo',
                'code': 'CANNOT_DELETE_SELF'
            }, status=400)
        
        # Obtener el usuario
        try:
            user = User.objects.get(user_id=user_id)
        except User.DoesNotExist:
            return JsonResponse({
                'success': False,
                'error': 'Usuario no encontrado',
                'code': 'USER_NOT_FOUND'
            }, status=404)
        
        # Guardar información antes de eliminar
        user_info = {
            'id': user.user_id,
            'username': user.username,
            'nombre': user.nombre,
            'apellido': user.apellido,
            'full_name': user.get_full_name(),
            'rol': user.rol
        }
        
        # Eliminar el usuario
        user.delete()
        
        return JsonResponse({
            'success': True,
            'message': f'Usuario {user_info["full_name"]} eliminado exitosamente',
            'deleted_user': user_info
        })

    except Exception as e:
        print(f"❌ Error al eliminar usuario: {e}")
        return JsonResponse({
            'success': False,
            'error': str(e),
            'code': 'SERVER_ERROR'
        }, status=500)


@csrf_exempt
@require_http_methods(["GET", "OPTIONS"])
def get_cajeros_by_tipo_tienda(request):
    """API para obtener cajeros filtrados por tipo de tienda (admin)"""
    if request.method == "OPTIONS":
        return JsonResponse({'success': True}, status=200)
    
    try:
        # Verificar autenticación JWT
        auth_header = request.META.get('HTTP_AUTHORIZATION', '')
        if not auth_header or not auth_header.startswith('Bearer '):
            return JsonResponse({
                'success': False,
                'error': 'Token de autorización requerido',
                'code': 'MISSING_TOKEN'
            }, status=401)
        
        token = auth_header.split(' ')[1]
        current_user = JWTManager.get_user_from_token(token)
        
        if not current_user.is_admin():
            return JsonResponse({
                'success': False,
                'error': 'Solo los administradores pueden ver los cajeros',
                'code': 'NOT_ADMIN'
            }, status=403)
        
        # Obtener tipo de tienda del query parameter
        tipo_tienda = request.GET.get('tipo_tienda', '')
        
        if not tipo_tienda:
            return JsonResponse({
                'success': False,
                'error': 'El parámetro tipo_tienda es requerido',
                'code': 'MISSING_PARAMETER'
            }, status=400)
        
        # Validar que el tipo de tienda sea válido
        tipos_validos = ['general', 'farmacia', 'abarrotes']
        if tipo_tienda not in tipos_validos:
            return JsonResponse({
                'success': False,
                'error': f'El tipo de tienda debe ser uno de: {", ".join(tipos_validos)}',
                'code': 'INVALID_TIPO_TIENDA'
            }, status=400)
        
        # Obtener cajeros filtrados por tipo de tienda
        cajeros = Cajero.objects.filter(tipo_tienda=tipo_tienda).order_by('-fecha_creacion')
        
        # Serializar cajeros
        cajeros_data = []
        for cajero in cajeros:
            # Manejar fechas
            fecha_nacimiento = cajero.fecha_nacimiento
            fecha_contratacion = cajero.fecha_contratacion
            fecha_creacion = cajero.fecha_creacion
            
            if isinstance(fecha_nacimiento, str):
                fecha_nacimiento_str = fecha_nacimiento
            elif fecha_nacimiento:
                fecha_nacimiento_str = fecha_nacimiento.isoformat()
            else:
                fecha_nacimiento_str = None
            
            if isinstance(fecha_contratacion, str):
                fecha_contratacion_str = fecha_contratacion
            elif fecha_contratacion:
                fecha_contratacion_str = fecha_contratacion.isoformat()
            else:
                fecha_contratacion_str = None
            
            if isinstance(fecha_creacion, str):
                fecha_creacion_str = fecha_creacion
            elif fecha_creacion:
                fecha_creacion_str = fecha_creacion.isoformat()
            else:
                fecha_creacion_str = None
            
            cajeros_data.append({
                'id': cajero.cajero_id,
                'codigo_cajero': cajero.codigo_cajero,
                'nombre': cajero.nombre,
                'apellido': cajero.apellido,
                'full_name': cajero.get_full_name(),
                'username': cajero.username,
                'correo': cajero.correo,
                'telefono': cajero.telefono,
                'direccion': cajero.direccion,
                'fecha_nacimiento': fecha_nacimiento_str,
                'tipo_tienda': cajero.tipo_tienda,
                'turno': cajero.turno,
                'estado': cajero.estado,
                'salario_base': float(cajero.salario_base) if cajero.salario_base else None,
                'fecha_contratacion': fecha_contratacion_str,
                'fecha_creacion': fecha_creacion_str,
                'notas': cajero.notas,
                'creado_por': {
                    'id': cajero.creado_por.user_id,
                    'nombre': cajero.creado_por.nombre,
                    'apellido': cajero.creado_por.apellido,
                    'full_name': cajero.creado_por.get_full_name()
                }
            })
        
        return JsonResponse({
            'success': True,
            'tipo_tienda': tipo_tienda,
            'total_cajeros': len(cajeros_data),
            'cajeros': cajeros_data,
            'consultado_por': current_user.get_full_name(),
            'consultado_en': timezone.now().isoformat()
        })
    
    except Exception as e:
        print(f"❌ Error al obtener cajeros por tipo de tienda: {e}")
        return JsonResponse({
            'success': False,
            'error': str(e),
            'code': 'SERVER_ERROR'
        }, status=500)


@csrf_exempt
@require_http_methods(["GET", "OPTIONS"])
def get_cajero_tipo_tienda(request, cajero_id):
    """API para obtener el tipo de tienda de un cajero (admin)"""
    if request.method == "OPTIONS":
        return JsonResponse({'success': True}, status=200)
    
    try:
        # Verificar autenticación JWT
        auth_header = request.META.get('HTTP_AUTHORIZATION', '')
        if not auth_header or not auth_header.startswith('Bearer '):
            return JsonResponse({
                'success': False,
                'error': 'Token de autorización requerido',
                'code': 'MISSING_TOKEN'
            }, status=401)
        
        token = auth_header.split(' ')[1]
        current_user = JWTManager.get_user_from_token(token)
        
        if not current_user.is_admin():
            return JsonResponse({
                'success': False,
                'error': 'Solo los administradores pueden ver el tipo de tienda',
                'code': 'NOT_ADMIN'
            }, status=403)
        
        # Obtener el cajero
        try:
            cajero = Cajero.objects.get(cajero_id=cajero_id)
        except Cajero.DoesNotExist:
            return JsonResponse({
                'success': False,
                'error': 'Cajero no encontrado',
                'code': 'CAJERO_NOT_FOUND'
            }, status=404)
        
        return JsonResponse({
            'success': True,
            'cajero': {
                'id': cajero.cajero_id,
                'codigo_cajero': cajero.codigo_cajero,
                'nombre': cajero.nombre,
                'apellido': cajero.apellido,
                'full_name': cajero.get_full_name(),
                'tipo_tienda': cajero.tipo_tienda,
                'consultado_por': current_user.get_full_name(),
                'consultado_en': timezone.now().isoformat()
            }
        })
    
    except Exception as e:
        print(f"❌ Error al obtener tipo de tienda: {e}")
        return JsonResponse({
            'success': False,
            'error': str(e),
            'code': 'SERVER_ERROR'
        }, status=500)


@csrf_exempt
@require_http_methods(["PUT", "OPTIONS"])
def update_cajero_tipo_tienda(request, cajero_id):
    """API para actualizar solo el tipo de tienda de un cajero (admin)"""
    if request.method == "OPTIONS":
        return JsonResponse({'success': True}, status=200)
    
    try:
        # Verificar autenticación JWT
        auth_header = request.META.get('HTTP_AUTHORIZATION', '')
        if not auth_header or not auth_header.startswith('Bearer '):
            return JsonResponse({
                'success': False,
                'error': 'Token de autorización requerido',
                'code': 'MISSING_TOKEN'
            }, status=401)
        
        token = auth_header.split(' ')[1]
        current_user = JWTManager.get_user_from_token(token)
        
        if not current_user.is_admin():
            return JsonResponse({
                'success': False,
                'error': 'Solo los administradores pueden actualizar el tipo de tienda',
                'code': 'NOT_ADMIN'
            }, status=403)
        
        # Obtener el cajero
        try:
            cajero = Cajero.objects.get(cajero_id=cajero_id)
        except Cajero.DoesNotExist:
            return JsonResponse({
                'success': False,
                'error': 'Cajero no encontrado',
                'code': 'CAJERO_NOT_FOUND'
            }, status=404)
        
        # Obtener datos del request
        data = json.loads(request.body)
        nuevo_tipo_tienda = data.get('tipo_tienda')
        
        if not nuevo_tipo_tienda:
            return JsonResponse({
                'success': False,
                'error': 'El campo tipo_tienda es requerido',
                'code': 'VALIDATION_ERROR'
            }, status=400)
        
        # Validar que el tipo de tienda sea válido
        tipos_validos = ['general', 'farmacia', 'abarrotes']
        if nuevo_tipo_tienda not in tipos_validos:
            return JsonResponse({
                'success': False,
                'error': f'El tipo de tienda debe ser uno de: {", ".join(tipos_validos)}',
                'code': 'INVALID_TIPO_TIENDA'
            }, status=400)
        
        # Actualizar solo el campo tipo_tienda
        tipo_tienda_anterior = cajero.tipo_tienda
        cajero.tipo_tienda = nuevo_tipo_tienda
        cajero.save(update_fields=['tipo_tienda'])
        
        return JsonResponse({
            'success': True,
            'message': f'Tipo de tienda actualizado de "{tipo_tienda_anterior}" a "{nuevo_tipo_tienda}"',
            'cajero': {
                'id': cajero.cajero_id,
                'codigo_cajero': cajero.codigo_cajero,
                'nombre': cajero.nombre,
                'apellido': cajero.apellido,
                'full_name': cajero.get_full_name(),
                'tipo_tienda_anterior': tipo_tienda_anterior,
                'tipo_tienda_actual': cajero.tipo_tienda,
                'actualizado_por': current_user.get_full_name(),
                'actualizado_en': timezone.now().isoformat()
            }
        })
    
    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'error': 'Datos JSON inválidos',
            'code': 'INVALID_JSON'
        }, status=400)
    except Exception as e:
        print(f"❌ Error al actualizar tipo de tienda: {e}")
        return JsonResponse({
            'success': False,
            'error': str(e),
            'code': 'SERVER_ERROR'
        }, status=500)


@csrf_exempt
@require_http_methods(["POST", "OPTIONS"])
def cajero_login(request):
    """API para el login de cajeros usando username y codigo_cajero"""
    if request.method == "OPTIONS":
        return JsonResponse({'success': True}, status=200)
    
    try:
        data = json.loads(request.body)
        username = data.get('username', '').strip()
        codigo_cajero = data.get('codigo_cajero', '').strip()
        
        if not username or not codigo_cajero:
            return JsonResponse({
                'success': False,
                'error': 'Username y código de cajero son requeridos',
                'code': 'MISSING_CREDENTIALS'
            }, status=400)
        
        # Buscar cajero por username y codigo_cajero
        try:
            cajero = Cajero.objects.get(username=username, codigo_cajero=codigo_cajero)
        except Cajero.DoesNotExist:
            return JsonResponse({
                'success': False,
                'error': 'Credenciales inválidas. Verifique su username y código de cajero.',
                'code': 'INVALID_CREDENTIALS'
            }, status=401)
        except Cajero.MultipleObjectsReturned:
            return JsonResponse({
                'success': False,
                'error': 'Error: Múltiples cajeros encontrados',
                'code': 'MULTIPLE_CAJEROS'
            }, status=400)
        
        # Verificar que el cajero esté activo
        if cajero.estado != 'activo':
            return JsonResponse({
                'success': False,
                'error': f'Su cuenta está {cajero.get_estado_display()}. Contacte al administrador.',
                'code': 'CAJERO_INACTIVE',
                'estado': cajero.estado
            }, status=403)
        
        # Información del cajero (sin tokens JWT ya que los cajeros no usan el mismo sistema de auth)
        return JsonResponse({
            'success': True,
            'message': f'¡Bienvenido {cajero.get_full_name()}!',
            'cajero': {
                'id': cajero.cajero_id,
                'codigo_cajero': cajero.codigo_cajero,
                'nombre': cajero.nombre,
                'apellido': cajero.apellido,
                'full_name': cajero.get_full_name(),
                'username': cajero.username,
                'correo': cajero.correo,
                'telefono': cajero.telefono,
                'direccion': cajero.direccion,
                'tipo_tienda': cajero.tipo_tienda,
                'turno': cajero.turno,
                'estado': cajero.estado,
                'fecha_contratacion': cajero.fecha_contratacion.isoformat() if cajero.fecha_contratacion else None,
                'notas': cajero.notas,
                'creado_por': {
                    'id': cajero.creado_por.user_id,
                    'nombre': cajero.creado_por.nombre,
                    'apellido': cajero.creado_por.apellido,
                    'full_name': cajero.creado_por.get_full_name()
                }
            },
            'login_at': timezone.now().isoformat()
        })
    
    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'error': 'Datos JSON inválidos',
            'code': 'INVALID_JSON'
        }, status=400)
    except Exception as e:
        print(f"❌ Error en login de cajero: {e}")
        return JsonResponse({
            'success': False,
            'error': str(e),
            'code': 'SERVER_ERROR'
        }, status=500)
