from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
import json
import sys
import os

# Agregar el directorio src al path para importar utils
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))
from utils.license_generator import LicenseGenerator

@csrf_exempt
@require_http_methods(["GET"])
def license_generator(request):
    """API para obtener información sobre la generación de licencias"""
    try:
        return JsonResponse({
            'success': True,
            'message': 'API de generación de licencias disponible',
            'endpoints': {
                'generate': '/license/api/generate/',
                'validate': '/license/api/validate/'
            },
            'info': 'Use el endpoint /license/api/generate/ para generar licencias'
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)

@csrf_exempt
@require_http_methods(["POST"])
def generate_license_api(request):
    """API para generar licencias"""
    try:
        data = json.loads(request.body)
        count = int(data.get('count', 1))
        
        if count < 1 or count > 100:
            return JsonResponse({
                'success': False,
                'error': 'El número de licencias debe estar entre 1 y 100'
            }, status=400)
        
        licenses = LicenseGenerator.generate_multiple_licenses(count)
        formatted_licenses = [LicenseGenerator.format_license(license) for license in licenses]
        
        return JsonResponse({
            'success': True,
            'licenses': licenses,
            'formatted_licenses': formatted_licenses,
            'count': count
        })
    except (ValueError, json.JSONDecodeError):
        return JsonResponse({
            'success': False,
            'error': 'Datos inválidos'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)

@csrf_exempt
@require_http_methods(["POST"])
def validate_license(request):
    """API para validar una licencia"""
    try:
        data = json.loads(request.body)
        license_key = data.get('license', '').replace('-', '')  # Remover guiones
        
        is_valid = LicenseGenerator.validate_license_format(license_key)
        
        return JsonResponse({
            'success': True,
            'valid': is_valid,
            'formatted': LicenseGenerator.format_license(license_key) if is_valid else None
        })
    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'error': 'Datos inválidos'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)
