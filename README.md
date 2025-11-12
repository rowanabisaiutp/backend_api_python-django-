# SEENVE POS - Sistema de Punto de Venta

## Descripción General

SEENVE POS es un sistema completo de punto de venta desarrollado en Flutter que permite gestionar inventario, procesar ventas y generar reportes para diferentes tipos de establecimientos comerciales.

## Características Principales

- **Gestión de Inventario**: Control de stock en tiempo real con alertas automáticas
- **Ventas Rápidas**: Procesamiento ágil de ventas con códigos de barras
- **Reportes Detallados**: Análisis de ventas con gráficos y estadísticas
- **Clientes VIP**: Gestión de base de clientes y programas de lealtad
- **Backup Automático**: Datos seguros en la nube
- **Multiplataforma**: Compatible con Windows, macOS, Linux, iOS y Android

## Tipos de Tienda Soportados

El sistema está configurado para tres tipos principales de establecimientos:

### 1. Farmacia de Medicinas
**Especializada en medicamentos y productos de salud**

#### Categorías de Productos:
- Analgésicos y Antiinflamatorios
- Antibióticos
- Medicamentos para Diabetes
- Medicamentos Cardiovasculares
- Medicamentos Respiratorios
- Vitaminas y Suplementos
- Medicamentos Gastrointestinales
- Medicamentos Dermatológicos
- Medicamentos Oftálmicos
- Medicamentos Neurológicos
- Medicamentos Controlados
- Productos de Venta Libre
- Primeros Auxilios
- Cuidado Personal
- Productos para Bebés
- Otros

#### Campos Específicos para Farmacia:

**Información Farmacéutica:**
- **Registro Sanitario COFEPRIS**: Número de registro sanitario oficial
- **Número de Lote**: Identificador del lote de fabricación
- **Fecha de Caducidad**: Fecha de vencimiento del producto
- **Laboratorio**: Empresa farmacéutica fabricante
- **Principio Activo**: Sustancia activa del medicamento
- **Concentración**: Dosificación del principio activo
- **Forma Farmacéutica**: Presentación (tableta, jarabe, inyección, etc.)
- **Vía de Administración**: Cómo se administra el medicamento
- **Categoría de Venta**: Clasificación de venta (controlado, libre, etc.)
- **Edad Mínima**: Restricción de edad para la venta
- **Temperatura de Almacenamiento**: Condiciones de conservación
- **Requiere Receta Médica**: Indicador si necesita prescripción

### 2. Tienda de Abarrotes
**Especializada en alimentos y bebidas**

#### Categorías de Productos:
- Bebidas
- Aceites
- Frutos Secos
- Cereales
- Endulzantes
- Superalimentos
- Lácteos
- Snacks
- Carnes
- Verduras
- Frutas
- Panadería
- Congelados
- Enlatados
- Otros

### 3. Tienda General
**Productos diversos y variados**

#### Categorías de Productos:
- Bebidas
- Aceites
- Frutos Secos
- Cereales
- Endulzantes
- Superalimentos
- Lácteos
- Snacks
- Cuidado Personal
- Limpieza
- Papelería
- Otros

## Campos de Productos Comunes

### Campos Básicos (Todos los tipos de tienda)
- **Nombre del Producto**: Nombre comercial del producto
- **Código**: Código interno del producto
- **Categoría**: Clasificación del producto según el tipo de tienda
- **Precio**: Precio de venta al público
- **Stock Actual**: Cantidad disponible en inventario
- **Stock Mínimo**: Nivel mínimo para alertas de reabastecimiento

### Campos Opcionales Adicionales
- **Código de Barras**: Código EAN/UPC para escaneo
- **Marca**: Marca comercial del producto
- **Proveedor**: Empresa que suministra el producto
- **Ubicación**: Lugar físico del producto en la tienda
- **Descripción**: Descripción detallada del producto
- **Imagen**: Fotografía del producto
- **SKU**: Código único de producto
- **Peso**: Peso del producto
- **Dimensiones**: Medidas del producto
- **País de Origen**: País donde fue fabricado
- **Garantía (meses)**: Tiempo de garantía en meses
- **Precio de Compra**: Costo de adquisición
- **Margen de Ganancia**: Porcentaje de ganancia
- **Descuento**: Descuento aplicable
- **Impuesto**: Impuesto aplicable
- **Stock Máximo**: Capacidad máxima de almacenamiento
- **Punto de Reorden**: Nivel para solicitar reabastecimiento
- **Activo**: Estado del producto (activo/inactivo)
- **Vendible**: Si está disponible para venta
- **Visible al Público**: Si aparece en catálogo público
- **Destacado**: Producto promocional
- **Etiquetas**: Tags adicionales para clasificación

### Campos SAT (Facturación)
- **Clave Producto SAT**: Código del catálogo SAT
- **Clave Unidad SAT**: Unidad de medida según SAT
- **Unidad de Medida**: Unidad de venta (pieza, kg, litro, etc.)

## Funcionalidades del Sistema

### 1. Módulo de Inventario
- **Gestión de Productos**: Agregar, editar y eliminar productos
- **Control de Stock**: Monitoreo en tiempo real del inventario
- **Alertas de Stock**: Notificaciones cuando el stock está bajo
- **Categorización**: Organización por categorías específicas del tipo de tienda
- **Búsqueda y Filtros**: Encontrar productos rápidamente
- **Estadísticas**: Métricas de inventario y rotación
- **Importación/Exportación**: Carga masiva de productos

### 2. Módulo de Ventas (POS)
- **Carrito de Compras**: Agregar productos al carrito de venta
- **Escaneo de Códigos**: Lectura de códigos de barras
- **Búsqueda de Productos**: Encontrar productos por nombre o código
- **Múltiples Métodos de Pago**: Efectivo, tarjeta, transferencia
- **Descuentos**: Aplicar descuentos a productos o venta total
- **Clientes**: Gestión de información del cliente
- **Recibos**: Generación automática de recibos de venta
- **Corte de Caja**: Cierre diario con resumen de ventas

### 3. Módulo de Caja
- **Apertura de Caja**: Inicio de sesión con monto inicial
- **Sesiones de Caja**: Control de sesiones de trabajo
- **Corte de Caja**: Cierre con conteo de efectivo
- **Reportes de Caja**: Resúmenes de ventas y movimientos
- **Control de Acceso**: Seguridad en las operaciones de caja

### 4. Módulo de Reportes
- **Ventas Diarias**: Reporte de ventas por día
- **Productos Más Vendidos**: Análisis de productos populares
- **Inventario**: Reportes de stock y rotación
- **Gráficos**: Visualizaciones de datos de ventas
- **Exportación**: Generar reportes en diferentes formatos

### 5. Módulo de Configuración
- **Configuración de Tienda**: Establecer tipo de negocio
- **Usuarios**: Gestión de usuarios del sistema
- **Permisos**: Control de acceso por rol
- **Backup**: Configuración de respaldos automáticos
- **Impresoras**: Configuración de dispositivos de impresión

## Flujo de Trabajo

### Configuración Inicial
1. **Selección de Tipo de Tienda**: Elegir entre Farmacia, Abarrotes o General
2. **Configuración de Licencia**: Activar el producto con clave de licencia
3. **Configuración de Usuario**: Crear cuenta de administrador

### Operación Diaria
1. **Apertura de Caja**: Iniciar sesión con monto inicial
2. **Gestión de Inventario**: Revisar y actualizar productos
3. **Procesamiento de Ventas**: Atender clientes y registrar ventas
4. **Corte de Caja**: Cerrar sesión con resumen de operaciones

### Mantenimiento
1. **Actualización de Productos**: Mantener información actualizada
2. **Reabastecimiento**: Solicitar productos cuando el stock está bajo
3. **Análisis de Reportes**: Revisar métricas de ventas e inventario
4. **Backup de Datos**: Realizar respaldos regulares

## Requisitos del Sistema

### Mínimos
- **Sistema Operativo**: Windows 10, macOS 10.14, Ubuntu 18.04, iOS 12, Android 8.0
- **Memoria RAM**: 4 GB
- **Almacenamiento**: 2 GB de espacio libre
- **Pantalla**: Resolución mínima 1024x768

### Recomendados
- **Memoria RAM**: 8 GB o más
- **Almacenamiento**: 10 GB de espacio libre
- **Pantalla**: Resolución 1920x1080 o superior
- **Conexión a Internet**: Para sincronización y respaldos

## Instalación y Configuración

1. **Descarga**: Obtener la aplicación desde el repositorio oficial
2. **Instalación**: Seguir las instrucciones del instalador
3. **Primera Configuración**: Ejecutar el asistente de configuración inicial
4. **Activación**: Ingresar la clave de licencia válida
5. **Configuración de Tienda**: Seleccionar el tipo de establecimiento
6. **Configuración de Usuario**: Crear cuenta de administrador

## Soporte y Contacto

Para soporte técnico, reportar errores o solicitar nuevas funcionalidades, contactar al equipo de desarrollo a través de los canales oficiales del proyecto.

---

**Versión**: 1.0.0  
**Última Actualización**: Diciembre 2024  
**Desarrollado por**: Equipo SEENVE