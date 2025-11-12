from django.db import models
from django.utils import timezone
from datetime import datetime
import uuid

class Client(models.Model):
    """Modelo para clientes"""
    
    TIPO_CLIENTE_CHOICES = [
        ('regular', 'Regular'),
        ('vip', 'VIP'),
    ]
    
    id = models.AutoField(primary_key=True)
    codigo_cliente = models.CharField(max_length=50, unique=True, blank=True, null=True, verbose_name="Código de Cliente")
    nombre = models.CharField(max_length=100, verbose_name="Nombre")
    apellidos = models.CharField(max_length=100, blank=True, null=True, verbose_name="Apellidos")
    email = models.EmailField(max_length=100, blank=True, null=True, verbose_name="Email")
    telefono = models.CharField(max_length=20, blank=True, null=True, verbose_name="Teléfono")
    direccion = models.TextField(blank=True, null=True, verbose_name="Dirección")
    rfc = models.CharField(max_length=13, blank=True, null=True, verbose_name="RFC")
    tipo_cliente = models.CharField(max_length=10, choices=TIPO_CLIENTE_CHOICES, default='regular', verbose_name="Tipo de Cliente")
    puntos_fidelidad = models.IntegerField(default=0, verbose_name="Puntos de Fidelidad")
    activo = models.BooleanField(default=True, verbose_name="Activo")
    notas = models.TextField(blank=True, null=True, verbose_name="Notas")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Creación")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Fecha de Actualización")
    
    class Meta:
        db_table = 'clients'
        verbose_name = 'Cliente'
        verbose_name_plural = 'Clientes'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.nombre} {self.apellidos or ''}".strip()
    
    def get_full_name(self):
        """Retorna el nombre completo del cliente"""
        return f"{self.nombre} {self.apellidos or ''}".strip()


class Product(models.Model):
    """Modelo completo para productos"""
    
    CATEGORIA_VENTA_CHOICES = [
        ('controlado', 'Controlado'),
        ('libre', 'Libre'),
        ('especial', 'Especial'),
    ]
    
    id = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=100, blank=True, null=True, verbose_name="Nombre")
    codigo = models.CharField(max_length=50, unique=True, blank=True, null=True, verbose_name="Código")
    precio = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True, verbose_name="Precio")
    stock = models.IntegerField(default=0, verbose_name="Stock")
    min_stock = models.IntegerField(default=0, verbose_name="Stock Mínimo")
    categoria = models.CharField(max_length=50, blank=True, null=True, verbose_name="Categoría")
    store_type_id = models.IntegerField(blank=True, null=True, verbose_name="Tipo de Tienda")
    
    # Campos Farmacéuticos
    registro_sanitario_cofepris = models.CharField(max_length=50, blank=True, null=True, verbose_name="Registro Sanitario COFEPRIS")
    numero_lote = models.CharField(max_length=50, blank=True, null=True, verbose_name="Número de Lote")
    fecha_caducidad = models.DateField(blank=True, null=True, verbose_name="Fecha de Caducidad")
    laboratorio = models.CharField(max_length=100, blank=True, null=True, verbose_name="Laboratorio")
    principio_activo = models.CharField(max_length=200, blank=True, null=True, verbose_name="Principio Activo")
    concentracion = models.CharField(max_length=50, blank=True, null=True, verbose_name="Concentración")
    forma_farmaceutica = models.CharField(max_length=50, blank=True, null=True, verbose_name="Forma Farmacéutica")
    via_administracion = models.CharField(max_length=50, blank=True, null=True, verbose_name="Vía de Administración")
    categoria_venta = models.CharField(max_length=20, choices=CATEGORIA_VENTA_CHOICES, blank=True, null=True, verbose_name="Categoría de Venta")
    edad_minima = models.IntegerField(blank=True, null=True, verbose_name="Edad Mínima")
    temperatura_almacenamiento = models.CharField(max_length=50, blank=True, null=True, verbose_name="Temperatura de Almacenamiento")
    requiere_receta = models.BooleanField(default=False, verbose_name="Requiere Receta")
    
    # Campos SAT (Facturación)
    clave_producto_sat = models.CharField(max_length=20, blank=True, null=True, verbose_name="Clave Producto SAT")
    clave_unidad_sat = models.CharField(max_length=10, blank=True, null=True, verbose_name="Clave Unidad SAT")
    unidad_medida = models.CharField(max_length=20, blank=True, null=True, verbose_name="Unidad de Medida")
    
    # Campos Opcionales Generales
    codigo_barras = models.CharField(max_length=50, blank=True, null=True, verbose_name="Código de Barras")
    marca = models.CharField(max_length=100, blank=True, null=True, verbose_name="Marca")
    proveedor = models.CharField(max_length=100, blank=True, null=True, verbose_name="Proveedor")
    ubicacion = models.CharField(max_length=100, blank=True, null=True, verbose_name="Ubicación")
    descripcion = models.TextField(blank=True, null=True, verbose_name="Descripción")
    imagen = models.CharField(max_length=255, blank=True, null=True, verbose_name="Imagen")
    especificaciones = models.TextField(blank=True, null=True, verbose_name="Especificaciones")
    
    # Campos de Control
    activo = models.BooleanField(default=True, verbose_name="Activo")
    vendible = models.BooleanField(default=True, verbose_name="Vendible")
    visible_publico = models.BooleanField(default=True, verbose_name="Visible al Público")
    destacado = models.BooleanField(default=False, verbose_name="Destacado")
    
    # Campos Financieros
    descuento = models.DecimalField(max_digits=5, decimal_places=2, default=0.00, verbose_name="Descuento")
    impuesto = models.DecimalField(max_digits=5, decimal_places=2, default=0.00, verbose_name="Impuesto")
    costo_promedio = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True, verbose_name="Costo Promedio")
    precio_compra = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True, verbose_name="Precio de Compra")
    margen_ganancia = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True, verbose_name="Margen de Ganancia")
    
    # Campos de Inventario Avanzado
    stock_maximo = models.IntegerField(blank=True, null=True, verbose_name="Stock Máximo")
    punto_reorden = models.IntegerField(blank=True, null=True, verbose_name="Punto de Reorden")
    subcategoria = models.CharField(max_length=50, blank=True, null=True, verbose_name="Subcategoría")
    etiquetas = models.TextField(blank=True, null=True, verbose_name="Etiquetas")
    
    # Campos Adicionales
    peso = models.DecimalField(max_digits=8, decimal_places=3, blank=True, null=True, verbose_name="Peso")
    dimensiones = models.CharField(max_length=50, blank=True, null=True, verbose_name="Dimensiones")
    codigo_proveedor = models.CharField(max_length=50, blank=True, null=True, verbose_name="Código Proveedor")
    tiempo_entrega = models.IntegerField(blank=True, null=True, verbose_name="Tiempo de Entrega")
    garantia_meses = models.IntegerField(blank=True, null=True, verbose_name="Garantía (Meses)")
    lote_fabricacion = models.CharField(max_length=50, blank=True, null=True, verbose_name="Lote de Fabricación")
    fecha_fabricacion = models.DateField(blank=True, null=True, verbose_name="Fecha de Fabricación")
    pais_origen = models.CharField(max_length=50, blank=True, null=True, verbose_name="País de Origen")
    certificaciones = models.TextField(blank=True, null=True, verbose_name="Certificaciones")
    
    # Códigos de Identificación
    sku = models.CharField(max_length=50, blank=True, null=True, verbose_name="SKU")
    ean = models.CharField(max_length=20, blank=True, null=True, verbose_name="EAN")
    upc = models.CharField(max_length=20, blank=True, null=True, verbose_name="UPC")
    isbn = models.CharField(max_length=20, blank=True, null=True, verbose_name="ISBN")
    
    # Campos de Sistema
    configuracion = models.TextField(blank=True, null=True, verbose_name="Configuración")
    metadatos = models.TextField(blank=True, null=True, verbose_name="Metadatos")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Creación")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Fecha de Actualización")
    created_by = models.CharField(max_length=50, blank=True, null=True, verbose_name="Creado Por")
    updated_by = models.CharField(max_length=50, blank=True, null=True, verbose_name="Actualizado Por")
    
    class Meta:
        db_table = 'products'
        verbose_name = 'Producto'
        verbose_name_plural = 'Productos'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.nombre} - {self.codigo}"
    
    def get_precio_con_impuesto(self):
        """Calcula el precio con impuesto"""
        if self.precio and self.impuesto:
            return self.precio * (1 + self.impuesto / 100)
        return self.precio
    
    def tiene_stock_bajo(self):
        """Verifica si el stock está por debajo del mínimo"""
        return self.stock < self.min_stock if self.min_stock else False
    
    def is_vencible(self):
        """Verifica si el producto tiene fecha de caducidad"""
        return self.fecha_caducidad is not None
    
    def is_proximo_a_vencer(self, days=30):
        """Verifica si el producto está próximo a vencer"""
        from datetime import timedelta
        if self.fecha_caducidad:
            return self.fecha_caducidad <= timedelta(days=days).days
        return False


class Sale(models.Model):
    """Modelo para ventas"""
    
    METODO_PAGO_CHOICES = [
        ('efectivo', 'Efectivo'),
        ('tarjeta', 'Tarjeta'),
        ('transferencia', 'Transferencia'),
        ('cheque', 'Cheque'),
    ]
    
    ESTADO_CHOICES = [
        ('completada', 'Completada'),
        ('cancelada', 'Cancelada'),
        ('pendiente', 'Pendiente'),
    ]
    
    id = models.AutoField(primary_key=True)
    folio = models.CharField(max_length=50, unique=True, verbose_name="Folio")
    fecha_venta = models.DateTimeField(default=timezone.now, verbose_name="Fecha de Venta")
    total = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Total")
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Subtotal")
    impuestos = models.DecimalField(max_digits=10, decimal_places=2, default=0.00, verbose_name="Impuestos")
    descuento = models.DecimalField(max_digits=10, decimal_places=2, default=0.00, verbose_name="Descuento")
    metodo_pago = models.CharField(max_length=20, choices=METODO_PAGO_CHOICES, verbose_name="Método de Pago")
    estado = models.CharField(max_length=20, choices=ESTADO_CHOICES, default='completada', verbose_name="Estado")
    
    # Relaciones
    cliente = models.ForeignKey(Client, on_delete=models.SET_NULL, null=True, blank=True, related_name='ventas', verbose_name="Cliente")
    vendedor_id = models.IntegerField(null=True, blank=True, verbose_name="ID del Vendedor")
    caja_id = models.IntegerField(null=True, blank=True, verbose_name="ID de Caja")
    
    observaciones = models.TextField(blank=True, null=True, verbose_name="Observaciones")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Creación")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Fecha de Actualización")
    
    class Meta:
        db_table = 'sales'
        verbose_name = 'Venta'
        verbose_name_plural = 'Ventas'
        ordering = ['-fecha_venta']
    
    def __str__(self):
        return f"Venta {self.folio} - {self.total}"
    
    def save(self, *args, **kwargs):
        if not self.folio:
            # Generar folio único
            self.folio = f"VENT-{datetime.now().strftime('%Y%m%d%H%M%S')}-{uuid.uuid4().hex[:6].upper()}"
        super().save(*args, **kwargs)


class SaleItem(models.Model):
    """Modelo para ítems de venta"""
    
    id = models.AutoField(primary_key=True)
    sale = models.ForeignKey(Sale, on_delete=models.CASCADE, related_name='items', verbose_name="Venta")
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='ventas', verbose_name="Producto")
    cantidad = models.IntegerField(verbose_name="Cantidad")
    precio_unitario = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Precio Unitario")
    descuento = models.DecimalField(max_digits=10, decimal_places=2, default=0.00, verbose_name="Descuento")
    impuesto = models.DecimalField(max_digits=10, decimal_places=2, default=0.00, verbose_name="Impuesto")
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Subtotal")
    total = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Total")
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Creación")
    
    class Meta:
        db_table = 'sale_items'
        verbose_name = 'Ítem de Venta'
        verbose_name_plural = 'Ítems de Venta'
        ordering = ['id']
    
    def __str__(self):
        return f"{self.product.nombre} x{self.cantidad} - ${self.total}"

