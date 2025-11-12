from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from datetime import datetime
import json
from django.db import models
from .models import Product

# Importar JWT utils
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
from src.utils.jwt_utils import JWTManager


@csrf_exempt
@require_http_methods(["POST", "OPTIONS"])
def create_product(request):
    """API para crear un producto"""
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
        
        # Cargar datos
        data = json.loads(request.body)
        
        # Filtrar solo los campos válidos del modelo Product
        valid_fields = [f.name for f in Product._meta.get_fields() if not f.auto_created]
        product_data = {k: v for k, v in data.items() if k in valid_fields}
        
        # Crear producto con solo campos válidos
        product = Product(**product_data)
        # Asignar el usuario que creó el producto
        if hasattr(user, 'get_full_name'):
            product.created_by = user.get_full_name()
        elif hasattr(user, 'username'):
            product.created_by = user.username
        product.save()
        
        return JsonResponse({
            'success': True,
            'message': f'Producto {product.nombre} creado exitosamente',
            'product': {
                'id': product.id,
                'nombre': product.nombre,
                'codigo': product.codigo,
                'precio': float(product.precio) if product.precio else None,
                'stock': product.stock,
                'min_stock': product.min_stock,
                'categoria': product.categoria,
                'marca': product.marca,
                'proveedor': product.proveedor,
                'descripcion': product.descripcion,
                'activo': product.activo,
                'vendible': product.vendible,
                'created_at': product.created_at.isoformat()
            }
        })
        
    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'error': 'Datos JSON inválidos',
            'code': 'INVALID_JSON'
        }, status=400)
    except Exception as e:
        print(f"❌ Error al crear producto: {e}")
        return JsonResponse({
            'success': False,
            'error': str(e),
            'code': 'SERVER_ERROR'
        }, status=500)


@csrf_exempt
@require_http_methods(["GET", "OPTIONS"])
def list_products(request):
    """API para listar todos los productos"""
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
        
        # Obtener filtros
        activo = request.GET.get('activo')
        categoria = request.GET.get('categoria')
        search = request.GET.get('search')
        
        products = Product.objects.all()
        
        if activo is not None:
            products = products.filter(activo=activo)
        if categoria:
            products = products.filter(categoria=categoria)
        if search:
            products = products.filter(
                models.Q(nombre__icontains=search) |
                models.Q(codigo__icontains=search) |
                models.Q(marca__icontains=search)
            )
        
        products = products.order_by('-created_at')
        
        products_data = []
        for product in products:
            products_data.append({
                'id': product.id,
                'nombre': product.nombre,
                'codigo': product.codigo,
                'precio': float(product.precio) if product.precio else None,
                'stock': product.stock,
                'min_stock': product.min_stock,
                'categoria': product.categoria,
                'marca': product.marca,
                'proveedor': product.proveedor,
                'activo': product.activo,
                'vendible': product.vendible,
                'stock_bajo': product.tiene_stock_bajo(),
                'created_at': product.created_at.isoformat()
            })
        
        return JsonResponse({
            'success': True,
            'message': f'Se encontraron {len(products_data)} productos',
            'products': products_data,
            'total': len(products_data)
        })
        
    except Exception as e:
        print(f"❌ Error al listar productos: {e}")
        return JsonResponse({
            'success': False,
            'error': str(e),
            'code': 'SERVER_ERROR'
        }, status=500)


@csrf_exempt
@require_http_methods(["GET", "OPTIONS"])
def get_product(request, product_id):
    """API para obtener un producto específico"""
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
        
        # Obtener producto
        try:
            product = Product.objects.get(id=product_id)
        except Product.DoesNotExist:
            return JsonResponse({
                'success': False,
                'error': 'Producto no encontrado',
                'code': 'PRODUCT_NOT_FOUND'
            }, status=404)
        
        # Preparar fechas
        fecha_caducidad = product.fecha_caducidad.isoformat() if product.fecha_caducidad else None
        fecha_fabricacion = product.fecha_fabricacion.isoformat() if product.fecha_fabricacion else None
        
        return JsonResponse({
            'success': True,
            'product': {
                'id': product.id,
                'nombre': product.nombre,
                'codigo': product.codigo,
                'precio': float(product.precio) if product.precio else None,
                'stock': product.stock,
                'min_stock': product.min_stock,
                'categoria': product.categoria,
                'marca': product.marca,
                'proveedor': product.proveedor,
                'descripcion': product.descripcion,
                'codigo_barras': product.codigo_barras,
                'categoria_venta': product.categoria_venta,
                'registro_sanitario_cofepris': product.registro_sanitario_cofepris,
                'laboratorio': product.laboratorio,
                'principio_activo': product.principio_activo,
                'fecha_caducidad': fecha_caducidad,
                'fecha_fabricacion': fecha_fabricacion,
                'activo': product.activo,
                'vendible': product.vendible,
                'stock_bajo': product.tiene_stock_bajo(),
                'created_at': product.created_at.isoformat(),
                'updated_at': product.updated_at.isoformat()
            }
        })
        
    except Exception as e:
        print(f"❌ Error al obtener producto: {e}")
        return JsonResponse({
            'success': False,
            'error': str(e),
            'code': 'SERVER_ERROR'
        }, status=500)


@csrf_exempt
@require_http_methods(["PUT", "PATCH", "OPTIONS"])
def update_product(request, product_id):
    """API para actualizar un producto"""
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
        
        # Obtener producto
        try:
            product = Product.objects.get(id=product_id)
        except Product.DoesNotExist:
            return JsonResponse({
                'success': False,
                'error': 'Producto no encontrado',
                'code': 'PRODUCT_NOT_FOUND'
            }, status=404)
        
        # Cargar datos
        data = json.loads(request.body)
        
        # Actualizar campos
        for field, value in data.items():
            if hasattr(product, field):
                setattr(product, field, value)
        
        product.save()
        
        return JsonResponse({
            'success': True,
            'message': f'Producto {product.nombre} actualizado exitosamente',
            'product': {
                'id': product.id,
                'nombre': product.nombre,
                'codigo': product.codigo,
                'precio': float(product.precio) if product.precio else None,
                'stock': product.stock,
                'activo': product.activo,
                'vendible': product.vendible
            }
        })
        
    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'error': 'Datos JSON inválidos',
            'code': 'INVALID_JSON'
        }, status=400)
    except Exception as e:
        print(f"❌ Error al actualizar producto: {e}")
        return JsonResponse({
            'success': False,
            'error': str(e),
            'code': 'SERVER_ERROR'
        }, status=500)


@csrf_exempt
@require_http_methods(["DELETE", "OPTIONS"])
def delete_product(request, product_id):
    """API para eliminar un producto"""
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
        
        # Obtener producto
        try:
            product = Product.objects.get(id=product_id)
        except Product.DoesNotExist:
            return JsonResponse({
                'success': False,
                'error': 'Producto no encontrado',
                'code': 'PRODUCT_NOT_FOUND'
            }, status=404)
        
        # Guardar info antes de eliminar
        product_info = {
            'id': product.id,
            'nombre': product.nombre,
            'codigo': product.codigo
        }
        
        product.delete()
        
        return JsonResponse({
            'success': True,
            'message': f'Producto {product_info["nombre"]} eliminado exitosamente',
            'deleted_product': product_info
        })
        
    except Exception as e:
        print(f"❌ Error al eliminar producto: {e}")
        return JsonResponse({
            'success': False,
            'error': str(e),
            'code': 'SERVER_ERROR'
        }, status=500)

