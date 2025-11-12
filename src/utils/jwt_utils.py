"""
Utilidades para manejo de JWT tokens
"""
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError
from django.contrib.auth import get_user_model
from datetime import datetime, timedelta
import jwt
from django.conf import settings

User = get_user_model()

class JWTManager:
    """Clase para manejo de tokens JWT"""
    
    @staticmethod
    def generate_tokens(user):
        """Genera access y refresh tokens para un usuario"""
        try:
            refresh = RefreshToken.for_user(user)
            
            # Agregar claims personalizados
            refresh['user_id'] = user.user_id
            refresh['username'] = user.username
            refresh['email'] = user.correo
            refresh['rol'] = user.rol
            refresh['full_name'] = user.get_full_name()
            
            access_token = refresh.access_token
            access_token['user_id'] = user.user_id
            access_token['username'] = user.username
            access_token['email'] = user.correo
            access_token['rol'] = user.rol
            access_token['full_name'] = user.get_full_name()
            
            return {
                'access': str(access_token),
                'refresh': str(refresh),
                'access_expires': access_token['exp'],
                'refresh_expires': refresh['exp']
            }
        except Exception as e:
            raise Exception(f"Error generando tokens: {str(e)}")
    
    @staticmethod
    def verify_token(token):
        """Verifica y decodifica un token JWT"""
        try:
            payload = jwt.decode(
                token, 
                settings.SECRET_KEY, 
                algorithms=['HS256']
            )
            return payload
        except jwt.ExpiredSignatureError:
            raise Exception("Token expirado")
        except jwt.InvalidTokenError:
            raise Exception("Token inválido")
    
    @staticmethod
    def get_user_from_token(token):
        """Obtiene el usuario desde un token JWT"""
        try:
            payload = JWTManager.verify_token(token)
            user_id = payload.get('user_id')
            
            if not user_id:
                raise Exception("Token no contiene user_id")
            
            user = User.objects.get(user_id=user_id)
            return user
        except User.DoesNotExist:
            raise Exception("Usuario no encontrado")
        except Exception as e:
            raise Exception(f"Error obteniendo usuario: {str(e)}")
    
    @staticmethod
    def blacklist_token(token):
        """Añade un token a la blacklist"""
        try:
            refresh_token = RefreshToken(token)
            refresh_token.blacklist()
            return True
        except TokenError:
            return False
