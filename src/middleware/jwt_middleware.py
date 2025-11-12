"""
Middleware para validación de tokens JWT
"""
from django.http import JsonResponse
from django.utils.deprecation import MiddlewareMixin
from src.utils.jwt_utils import JWTManager
import re

class JWTMiddleware(MiddlewareMixin):
    """Middleware para validar tokens JWT en cada petición"""
    
    # Rutas que no requieren autenticación
    EXEMPT_PATHS = [
        r'^/users/login/',
        r'^/users/cajeros/login/',   # Login de cajeros (subusuarios del admin)
        r'^/users/admin/register/',
        r'^/users/verify/license/',  # Verificación de licencia (no requiere token)
        r'^/users/activate/pos/',     # Activación de POS (no requiere token)
        r'^/admin/',
        r'^/static/',
        r'^/media/',
    ]
    
    def process_request(self, request):
        """Procesa cada petición para validar el token JWT"""
        
        # Verificar si la ruta está exenta
        if self.is_exempt_path(request.path):
            return None
        
        # Obtener el token del header Authorization
        auth_header = request.META.get('HTTP_AUTHORIZATION', '')
        
        if not auth_header:
            return JsonResponse({
                'success': False,
                'error': 'Token de autorización requerido',
                'code': 'MISSING_TOKEN'
            }, status=401)
        
        # Verificar formato Bearer token
        if not auth_header.startswith('Bearer '):
            return JsonResponse({
                'success': False,
                'error': 'Formato de token inválido. Use: Bearer <token>',
                'code': 'INVALID_TOKEN_FORMAT'
            }, status=401)
        
        # Extraer el token
        token = auth_header.split(' ')[1]
        
        try:
            # Verificar y obtener usuario del token
            user = JWTManager.get_user_from_token(token)
            
            # Verificar que el usuario esté activo
            if not user.is_active:
                return JsonResponse({
                    'success': False,
                    'error': 'Usuario inactivo',
                    'code': 'USER_INACTIVE'
                }, status=403)
            
            # Añadir usuario a la petición
            request.user = user
            request.jwt_token = token
            
        except Exception as e:
            return JsonResponse({
                'success': False,
                'error': f'Token inválido: {str(e)}',
                'code': 'INVALID_TOKEN'
            }, status=401)
        
        return None
    
    def is_exempt_path(self, path):
        """Verifica si la ruta está exenta de autenticación"""
        for pattern in self.EXEMPT_PATHS:
            if re.match(pattern, path):
                return True
        return False
