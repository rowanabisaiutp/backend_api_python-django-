from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.utils import timezone
from django.db import models
from datetime import datetime
import json
from .models import Sale, SaleItem, Client, Product
from .views_products import create_product, list_products, get_product, update_product, delete_product

# Importar JWT utils
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
from src.utils.jwt_utils import JWTManager
from src.apps.users.models import Users


@csrf_exempt
@require_http_methods(["POST", "OPTIONS"])
def create_sale(request):
    """API para crear una venta"""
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
        items_data = data.get('items', [])
        
        # Crear la venta
        sale = Sale(
            cliente_id=data.get('cliente_id'),
            vendedor_id=data.get('vendedor_id'),  # ID del cajero
            caja_id=data.get('caja_id'),
            subtotal=data.get('subtotal', 0),
            impuestos=data.get('impuestos', 0),
            descuento=data.get('descuento', 0),
            total=data.get('total', 0),
            metodo_pago=data.get('metodo_pago', 'efectivo'),
            estado=data.get('estado', 'completada'),
            observaciones=data.get('observaciones', '')
        )
        sale.save()
        
        # Crear los items de la venta
        items = []
        for item_data in items_data:
            item = SaleItem(
                sale=sale,
                product_id=item_data.get('product_id'),
                cantidad=item_data.get('cantidad', 1),
                precio_unitario=item_data.get('precio_unitario', 0),
                descuento=item_data.get('descuento', 0),
                impuesto=item_data.get('impuesto', 0),
                subtotal=item_data.get('subtotal', 0),
                total=item_data.get('total', 0)
            )
            item.save()
            items.append({
                'id': item.id,
                'product_id': item.product.id,
                'product_name': item.product.nombre,
                'cantidad': item.cantidad,
                'precio_unitario': float(item.precio_unitario),
                'descuento': float(item.descuento),
                'impuesto': float(item.impuesto),
                'subtotal': float(item.subtotal),
                'total': float(item.total)
            })
        
        # Preparar respuesta
        return JsonResponse({
            'success': True,
            'message': f'Venta {sale.folio} creada exitosamente',
            'sale': {
                'id': sale.id,
                'folio': sale.folio,
                'fecha_venta': sale.fecha_venta.isoformat(),
                'subtotal': float(sale.subtotal),
                'impuestos': float(sale.impuestos),
                'descuento': float(sale.descuento),
                'total': float(sale.total),
                'metodo_pago': sale.metodo_pago,
                'estado': sale.estado,
                'cliente_id': sale.cliente_id if sale.cliente else None,
                'cliente_nombre': sale.cliente.get_full_name() if sale.cliente else None,
                'vendedor_id': sale.vendedor_id,
                'caja_id': sale.caja_id,
                'observaciones': sale.observaciones,
                'items': items
            }
        })
        
    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'error': 'Datos JSON inválidos',
            'code': 'INVALID_JSON'
        }, status=400)
    except Exception as e:
        print(f"❌ Error al crear venta: {e}")
        return JsonResponse({
            'success': False,
            'error': str(e),
            'code': 'SERVER_ERROR'
        }, status=500)


@csrf_exempt
@require_http_methods(["GET", "OPTIONS"])
def list_sales(request):
    """API para listar todas las ventas"""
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
        
        # Obtener filtros opcionales
        vendedor_id = request.GET.get('vendedor_id')
        estado = request.GET.get('estado')
        fecha_desde = request.GET.get('fecha_desde')
        fecha_hasta = request.GET.get('fecha_hasta')
        
        # Consulta base
        sales = Sale.objects.all()
        
        # Aplicar filtros
        if vendedor_id:
            sales = sales.filter(vendedor_id=vendedor_id)
        if estado:
            sales = sales.filter(estado=estado)
        if fecha_desde:
            sales = sales.filter(fecha_venta__gte=fecha_desde)
        if fecha_hasta:
            sales = sales.filter(fecha_venta__lte=fecha_hasta)
        
        # Ordenar por fecha descendente
        sales = sales.order_by('-fecha_venta')
        
        # Preparar respuesta
        sales_data = []
        for sale in sales:
            sales_data.append({
                'id': sale.id,
                'folio': sale.folio,
                'fecha_venta': sale.fecha_venta.isoformat(),
                'total': float(sale.total),
                'subtotal': float(sale.subtotal),
                'impuestos': float(sale.impuestos),
                'descuento': float(sale.descuento),
                'metodo_pago': sale.metodo_pago,
                'estado': sale.estado,
                'cliente_id': sale.cliente_id if sale.cliente else None,
                'cliente_nombre': sale.cliente.get_full_name() if sale.cliente else None,
                'vendedor_id': sale.vendedor_id,
                'caja_id': sale.caja_id,
                'items_count': sale.items.count()
            })
        
        return JsonResponse({
            'success': True,
            'message': f'Se encontraron {len(sales_data)} ventas',
            'sales': sales_data,
            'total': len(sales_data)
        })
        
    except Exception as e:
        print(f"❌ Error al listar ventas: {e}")
        return JsonResponse({
            'success': False,
            'error': str(e),
            'code': 'SERVER_ERROR'
        }, status=500)


@csrf_exempt
@require_http_methods(["GET", "OPTIONS"])
def get_sale(request, sale_id):
    """API para obtener una venta específica"""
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
        
        # Obtener la venta
        try:
            sale = Sale.objects.get(id=sale_id)
        except Sale.DoesNotExist:
            return JsonResponse({
                'success': False,
                'error': 'Venta no encontrada',
                'code': 'SALE_NOT_FOUND'
            }, status=404)
        
        # Obtener items de la venta
        items = []
        for item in sale.items.all():
            items.append({
                'id': item.id,
                'product_id': item.product.id,
                'product_name': item.product.nombre,
                'product_codigo': item.product.codigo,
                'cantidad': item.cantidad,
                'precio_unitario': float(item.precio_unitario),
                'descuento': float(item.descuento),
                'impuesto': float(item.impuesto),
                'subtotal': float(item.subtotal),
                'total': float(item.total)
            })
        
        return JsonResponse({
            'success': True,
            'sale': {
                'id': sale.id,
                'folio': sale.folio,
                'fecha_venta': sale.fecha_venta.isoformat(),
                'subtotal': float(sale.subtotal),
                'impuestos': float(sale.impuestos),
                'descuento': float(sale.descuento),
                'total': float(sale.total),
                'metodo_pago': sale.metodo_pago,
                'estado': sale.estado,
                'cliente_id': sale.cliente_id if sale.cliente else None,
                'cliente_nombre': sale.cliente.get_full_name() if sale.cliente else None,
                'vendedor_id': sale.vendedor_id,
                'caja_id': sale.caja_id,
                'observaciones': sale.observaciones,
                'created_at': sale.created_at.isoformat(),
                'updated_at': sale.updated_at.isoformat(),
                'items': items
            }
        })
        
    except Exception as e:
        print(f"❌ Error al obtener venta: {e}")
        return JsonResponse({
            'success': False,
            'error': str(e),
            'code': 'SERVER_ERROR'
        }, status=500)


@csrf_exempt
@require_http_methods(["GET", "OPTIONS"])
def get_sales_by_seller(request, vendedor_id):
    """API para obtener ventas por cajero"""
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
        
        # Obtener ventas del cajero
        sales = Sale.objects.filter(vendedor_id=vendedor_id).order_by('-fecha_venta')
        
        sales_data = []
        for sale in sales:
            sales_data.append({
                'id': sale.id,
                'folio': sale.folio,
                'fecha_venta': sale.fecha_venta.isoformat(),
                'total': float(sale.total),
                'subtotal': float(sale.subtotal),
                'impuestos': float(sale.impuestos),
                'descuento': float(sale.descuento),
                'metodo_pago': sale.metodo_pago,
                'estado': sale.estado,
                'cliente_id': sale.cliente_id if sale.cliente else None,
                'cliente_nombre': sale.cliente.get_full_name() if sale.cliente else None,
                'caja_id': sale.caja_id,
                'items_count': sale.items.count()
            })
        
        return JsonResponse({
            'success': True,
            'message': f'Cajero {vendedor_id} tiene {len(sales_data)} ventas',
            'vendedor_id': vendedor_id,
            'sales': sales_data,
            'total': len(sales_data)
        })
        
    except Exception as e:
        print(f"❌ Error al obtener ventas por cajero: {e}")
        return JsonResponse({
            'success': False,
            'error': str(e),
            'code': 'SERVER_ERROR'
        }, status=500)

