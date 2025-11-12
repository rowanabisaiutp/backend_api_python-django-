-- ================================================
-- TABLA 1: licenses - Licencias del Sistema
-- ================================================
CREATE TABLE IF NOT EXISTS licenses (
    id INT AUTO_INCREMENT PRIMARY KEY,
    license_key VARCHAR(100) NOT NULL UNIQUE,
    product_name VARCHAR(100) NOT NULL,
    version VARCHAR(20) NOT NULL,
    status VARCHAR(20) DEFAULT 'inactive',
    activation_date TIMESTAMP NULL,
    expiration_date TIMESTAMP NULL,
    max_activations INT DEFAULT 1,
    current_activations INT DEFAULT 0,
    hardware_id VARCHAR(255) NULL,
    customer_name VARCHAR(100) NULL,
    customer_email VARCHAR(100) NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_license_key (license_key),
    INDEX idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ================================================
-- TABLA 2: users - Usuarios del Sistema
-- ================================================
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    email VARCHAR(100) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    salt VARCHAR(255) NOT NULL,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    role VARCHAR(20) DEFAULT 'admin',
    
    -- Campos adicionales del sistema
    nombre VARCHAR(100) NULL,
    apellido VARCHAR(100) NULL,
    correo VARCHAR(150) NULL UNIQUE,
    rol ENUM('cajero', 'admin', 'supervisor') DEFAULT 'admin',
    activo BOOLEAN DEFAULT TRUE,
    fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    ultimo_login TIMESTAMP NULL,
    license_key VARCHAR(16) NULL UNIQUE,
    
    -- Configuración de tienda
    tipo_tienda ENUM('farmacia', 'abarrotes', 'general') DEFAULT 'general',
    nombre_tienda VARCHAR(200) NULL,
    telefono_tienda VARCHAR(20) NULL,
    direccion_tienda TEXT NULL,
    rfc_tienda VARCHAR(13) NULL,
    clave_interior VARCHAR(20) NULL,
    codigo_postal VARCHAR(10) NULL,
    
    -- Campos de seguridad
    is_active BOOLEAN DEFAULT TRUE,
    login_attempts INT DEFAULT 0,
    locked_until TIMESTAMP NULL,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    INDEX idx_username (username),
    INDEX idx_email (email),
    INDEX idx_role (role),
    INDEX idx_is_active (is_active),
    INDEX idx_tipo_tienda (tipo_tienda),
    INDEX idx_license_key (license_key)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ================================================
-- TABLA 3: store_types - Tipos de Tienda
-- ================================================
CREATE TABLE IF NOT EXISTS store_types (
    id INT AUTO_INCREMENT PRIMARY KEY,
    codigo VARCHAR(20) NOT NULL UNIQUE,
    nombre VARCHAR(50) NOT NULL,
    descripcion TEXT NULL,
    activo BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_codigo (codigo),
    INDEX idx_activo (activo)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ================================================
-- TABLA 4: store_type_field_config - Configuración de Campos
-- ================================================
CREATE TABLE IF NOT EXISTS store_type_field_config (
    id INT AUTO_INCREMENT PRIMARY KEY,
    store_type_id INT NOT NULL,
    field_name VARCHAR(50) NOT NULL,
    is_required BOOLEAN DEFAULT FALSE,
    is_visible BOOLEAN DEFAULT TRUE,
    field_group VARCHAR(30) NOT NULL,
    display_order INT DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (store_type_id) REFERENCES store_types(id) ON DELETE CASCADE,
    UNIQUE KEY unique_store_field (store_type_id, field_name),
    INDEX idx_store_type_id (store_type_id),
    INDEX idx_field_name (field_name),
    INDEX idx_field_group (field_group)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ================================================
-- TABLA 5: products - Productos
-- ================================================
CREATE TABLE IF NOT EXISTS products (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100) NULL,
    codigo VARCHAR(50) UNIQUE NULL,
    precio DECIMAL(10,2) NULL,
    stock INT DEFAULT 0,
    min_stock INT DEFAULT 0,
    categoria VARCHAR(50) NULL,
    store_type_id INT NULL,
    
    -- Campos Farmacéuticos (Solo para tipo Farmacia)
    registro_sanitario_cofepris VARCHAR(50) NULL,
    numero_lote VARCHAR(50) NULL,
    fecha_caducidad DATE NULL,
    laboratorio VARCHAR(100) NULL,
    principio_activo VARCHAR(200) NULL,
    concentracion VARCHAR(50) NULL,
    forma_farmaceutica VARCHAR(50) NULL,
    via_administracion VARCHAR(50) NULL,
    categoria_venta ENUM('controlado', 'libre', 'especial') NULL,
    edad_minima INT NULL,
    temperatura_almacenamiento VARCHAR(50) NULL,
    requiere_receta BOOLEAN DEFAULT FALSE,
    
    -- Campos SAT (Facturación)
    clave_producto_sat VARCHAR(20) NULL,
    clave_unidad_sat VARCHAR(10) NULL,
    unidad_medida VARCHAR(20) NULL,
    
    -- Campos Opcionales Generales
    codigo_barras VARCHAR(50) NULL,
    marca VARCHAR(100) NULL,
    proveedor VARCHAR(100) NULL,
    ubicacion VARCHAR(100) NULL,
    descripcion TEXT NULL,
    imagen VARCHAR(255) NULL,
    especificaciones TEXT NULL,
    
    -- Campos de Control
    activo BOOLEAN DEFAULT TRUE,
    vendible BOOLEAN DEFAULT TRUE,
    visible_publico BOOLEAN DEFAULT TRUE,
    destacado BOOLEAN DEFAULT FALSE,
    
    -- Campos Financieros
    descuento DECIMAL(5,2) NULL DEFAULT 0.00,
    impuesto DECIMAL(5,2) NULL DEFAULT 0.00,
    costo_promedio DECIMAL(10,2) NULL,
    precio_compra DECIMAL(10,2) NULL,
    margen_ganancia DECIMAL(5,2) NULL,
    
    -- Campos de Inventario Avanzado
    stock_maximo INT NULL,
    punto_reorden INT NULL,
    subcategoria VARCHAR(50) NULL,
    etiquetas TEXT NULL,
    
    -- Campos Adicionales
    peso DECIMAL(8,3) NULL,
    dimensiones VARCHAR(50) NULL,
    codigo_proveedor VARCHAR(50) NULL,
    tiempo_entrega INT NULL,
    garantia_meses INT NULL,
    lote_fabricacion VARCHAR(50) NULL,
    fecha_fabricacion DATE NULL,
    pais_origen VARCHAR(50) NULL,
    certificaciones TEXT NULL,
    
    -- Códigos de Identificación
    sku VARCHAR(50) NULL,
    ean VARCHAR(20) NULL,
    upc VARCHAR(20) NULL,
    isbn VARCHAR(20) NULL,
    
    -- Campos de Sistema
    configuracion TEXT NULL,
    metadatos TEXT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    created_by VARCHAR(50) NULL,
    updated_by VARCHAR(50) NULL,
    
    FOREIGN KEY (store_type_id) REFERENCES store_types(id) ON DELETE RESTRICT,
    INDEX idx_codigo (codigo),
    INDEX idx_nombre (nombre),
    INDEX idx_categoria (categoria),
    INDEX idx_store_type_id (store_type_id),
    INDEX idx_stock (stock),
    INDEX idx_activo (activo),
    INDEX idx_vendible (vendible),
    INDEX idx_created_at (created_at),
    INDEX idx_codigo_barras (codigo_barras),
    INDEX idx_sku (sku),
    INDEX idx_proveedor (proveedor),
    INDEX idx_busqueda (nombre, categoria, activo)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ================================================
-- TABLA 6: clients - Clientes
-- ================================================
CREATE TABLE IF NOT EXISTS clients (
    id INT AUTO_INCREMENT PRIMARY KEY,
    codigo_cliente VARCHAR(50) NULL UNIQUE,
    nombre VARCHAR(100) NOT NULL,
    apellidos VARCHAR(100) NULL,
    email VARCHAR(100) NULL,
    telefono VARCHAR(20) NULL,
    direccion TEXT NULL,
    rfc VARCHAR(13) NULL,
    tipo_cliente ENUM('regular', 'vip') DEFAULT 'regular',
    puntos_fidelidad INT DEFAULT 0,
    activo BOOLEAN DEFAULT TRUE,
    notas TEXT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_codigo_cliente (codigo_cliente),
    INDEX idx_nombre (nombre),
    INDEX idx_email (email),
    INDEX idx_rfc (rfc),
    INDEX idx_tipo_cliente (tipo_cliente),
    INDEX idx_activo (activo)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ================================================
-- TABLA 7: sellers - Vendedores/Cajeros
-- ================================================
CREATE TABLE IF NOT EXISTS sellers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    codigo_cajero VARCHAR(20) NOT NULL UNIQUE,
    nombre VARCHAR(100) NOT NULL,
    apellidos VARCHAR(100) NULL,
    username VARCHAR(50) UNIQUE NULL,
    tipo_tienda ENUM('general', 'farmacia', 'abarrotes') DEFAULT 'general',
    email VARCHAR(100) NOT NULL UNIQUE,
    telefono VARCHAR(20) NULL,
    direccion TEXT NULL,
    fecha_nacimiento DATE NULL,
    fecha_contratacion DATE NULL,
    turno ENUM('matutino', 'vespertino', 'nocturno', 'mixto') DEFAULT 'mixto',
    estado ENUM('activo', 'inactivo', 'suspendido') DEFAULT 'activo',
    salario_base DECIMAL(10,2) NULL,
    usuario VARCHAR(50) UNIQUE NULL,
    creado_por_id INT NULL,
    notas TEXT NULL,
    activo BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_codigo_cajero (codigo_cajero),
    INDEX idx_usuario (usuario),
    INDEX idx_tipo_tienda (tipo_tienda),
    INDEX idx_estado (estado),
    INDEX idx_activo (activo)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ================================================
-- TABLA 8: cash_registers - Cajas Registradoras
-- ================================================
CREATE TABLE IF NOT EXISTS cash_registers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(50) NOT NULL,
    ubicacion VARCHAR(100) NULL,
    activo BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_activo (activo)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ================================================
-- TABLA 9: taxes - Impuestos
-- ================================================
CREATE TABLE IF NOT EXISTS taxes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    codigo VARCHAR(20) NOT NULL UNIQUE,
    nombre VARCHAR(100) NOT NULL,
    porcentaje DECIMAL(5,2) NOT NULL COMMENT 'Porcentaje de impuesto (ej: 16.00 para IVA)',
    descripcion TEXT NULL,
    activo BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_codigo (codigo),
    INDEX idx_activo (activo)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ================================================
-- TABLA 10: payment_methods - Métodos de Pago
-- ================================================
CREATE TABLE IF NOT EXISTS payment_methods (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(50) NOT NULL,
    codigo VARCHAR(20) NOT NULL UNIQUE,
    activo BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_codigo (codigo)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ================================================
-- TABLA 11: sales - Ventas
-- ================================================
CREATE TABLE IF NOT EXISTS sales (
    id INT AUTO_INCREMENT PRIMARY KEY,
    folio VARCHAR(50) NOT NULL UNIQUE,
    fecha_venta TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    total DECIMAL(10,2) NOT NULL,
    subtotal DECIMAL(10,2) NOT NULL,
    impuestos DECIMAL(10,2) DEFAULT 0.00,
    descuento DECIMAL(10,2) DEFAULT 0.00,
    metodo_pago VARCHAR(20) NOT NULL,
    estado VARCHAR(20) DEFAULT 'completada',
    cliente_id INT NULL,
    vendedor_id INT NULL,
    caja_id INT NULL,
    observaciones TEXT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    FOREIGN KEY (cliente_id) REFERENCES clients(id) ON DELETE SET NULL,
    FOREIGN KEY (vendedor_id) REFERENCES sellers(id) ON DELETE SET NULL,
    FOREIGN KEY (caja_id) REFERENCES cash_registers(id) ON DELETE SET NULL,
    
    INDEX idx_fecha_venta (fecha_venta),
    INDEX idx_folio (folio),
    INDEX idx_estado (estado),
    INDEX idx_cliente (cliente_id),
    INDEX idx_vendedor (vendedor_id),
    INDEX idx_caja (caja_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ================================================
-- TABLA 12: sale_items - Detalle de Ventas
-- ================================================
CREATE TABLE IF NOT EXISTS sale_items (
    id INT AUTO_INCREMENT PRIMARY KEY,
    sale_id INT NOT NULL,
    product_id INT NOT NULL,
    cantidad INT NOT NULL,
    precio_unitario DECIMAL(10,2) NOT NULL,
    descuento DECIMAL(10,2) DEFAULT 0.00,
    impuesto DECIMAL(10,2) DEFAULT 0.00,
    subtotal DECIMAL(10,2) NOT NULL,
    total DECIMAL(10,2) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (sale_id) REFERENCES sales(id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE RESTRICT,
    
    INDEX idx_sale_id (sale_id),
    INDEX idx_product_id (product_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ================================================
-- TABLA 13: cash_box_sessions - Sesiones de Caja
-- ================================================
CREATE TABLE IF NOT EXISTS cash_box_sessions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    cash_register_id INT NOT NULL,
    user_id INT NOT NULL,
    username VARCHAR(50) NOT NULL,
    session_type VARCHAR(20) NOT NULL CHECK (session_type IN ('apertura', 'cierre', 'corte')),
    monto_inicial DECIMAL(10,2) DEFAULT 0.00,
    monto_final DECIMAL(10,2) DEFAULT 0.00,
    monto_esperado DECIMAL(10,2) DEFAULT 0.00,
    diferencia DECIMAL(10,2) DEFAULT 0.00,
    total_ventas DECIMAL(10,2) DEFAULT 0.00,
    total_efectivo DECIMAL(10,2) DEFAULT 0.00,
    total_tarjeta DECIMAL(10,2) DEFAULT 0.00,
    total_transferencia DECIMAL(10,2) DEFAULT 0.00,
    total_cheques DECIMAL(10,2) DEFAULT 0.00,
    total_descuentos DECIMAL(10,2) DEFAULT 0.00,
    total_impuestos DECIMAL(10,2) DEFAULT 0.00,
    numero_ventas INT DEFAULT 0,
    numero_devoluciones INT DEFAULT 0,
    total_devoluciones DECIMAL(10,2) DEFAULT 0.00,
    observaciones TEXT NULL,
    estado VARCHAR(20) DEFAULT 'activa' CHECK (estado IN ('activa', 'cerrada', 'suspendida')),
    fecha_apertura TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    fecha_cierre TIMESTAMP NULL,
    duracion_minutos INT NULL,
    ip_address VARCHAR(45) NULL,
    user_agent TEXT NULL,
    supervisor_id INT NULL,
    supervisor_name VARCHAR(100) NULL,
    autorizacion_supervisor BOOLEAN DEFAULT FALSE,
    motivo_suspension TEXT NULL,
    documentos_adjuntos TEXT NULL,
    metadatos TEXT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    FOREIGN KEY (cash_register_id) REFERENCES cash_registers(id) ON DELETE RESTRICT,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE RESTRICT,
    FOREIGN KEY (supervisor_id) REFERENCES users(id) ON DELETE SET NULL,
    
    INDEX idx_user_id (user_id),
    INDEX idx_cash_register_id (cash_register_id),
    INDEX idx_estado (estado),
    INDEX idx_fecha_apertura (fecha_apertura)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ================================================
-- TABLA 14: cash_movements - Movimientos de Efectivo
-- ================================================
CREATE TABLE IF NOT EXISTS cash_movements (
    id INT AUTO_INCREMENT PRIMARY KEY,
    cash_box_session_id INT NOT NULL,
    movement_type VARCHAR(20) NOT NULL CHECK (movement_type IN ('entrada', 'salida', 'retiro', 'deposito', 'cambio', 'gasto', 'ingreso_extra')),
    amount DECIMAL(10,2) NOT NULL,
    concept VARCHAR(100) NOT NULL,
    description TEXT NULL,
    reference_number VARCHAR(50) NULL,
    payment_method VARCHAR(20) DEFAULT 'efectivo',
    authorized_by INT NULL,
    authorized_by_name VARCHAR(100) NULL,
    receipt_number VARCHAR(50) NULL,
    categoria VARCHAR(50) NULL,
    subcategoria VARCHAR(50) NULL,
    tags TEXT NULL,
    attachments TEXT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_by INT NULL,
    
    FOREIGN KEY (cash_box_session_id) REFERENCES cash_box_sessions(id) ON DELETE CASCADE,
    FOREIGN KEY (authorized_by) REFERENCES users(id) ON DELETE SET NULL,
    FOREIGN KEY (created_by) REFERENCES users(id) ON DELETE SET NULL,
    
    INDEX idx_cash_box_session_id (cash_box_session_id),
    INDEX idx_movement_type (movement_type),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ================================================
-- TABLA 15: cash_box_audit - Auditoría de Caja
-- ================================================
CREATE TABLE IF NOT EXISTS cash_box_audit (
    id INT AUTO_INCREMENT PRIMARY KEY,
    cash_box_session_id INT NOT NULL,
    audit_type VARCHAR(30) NOT NULL CHECK (audit_type IN ('apertura', 'cierre', 'corte_parcial', 'movimiento', 'suspension', 'revision')),
    previous_amount DECIMAL(10,2) NULL,
    new_amount DECIMAL(10,2) NULL,
    difference DECIMAL(10,2) NULL,
    action_description TEXT NOT NULL,
    performed_by INT NOT NULL,
    performed_by_name VARCHAR(100) NOT NULL,
    ip_address VARCHAR(45) NULL,
    user_agent TEXT NULL,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    metadata TEXT NULL,
    
    FOREIGN KEY (cash_box_session_id) REFERENCES cash_box_sessions(id) ON DELETE CASCADE,
    FOREIGN KEY (performed_by) REFERENCES users(id) ON DELETE RESTRICT,
    
    INDEX idx_cash_box_session_id (cash_box_session_id),
    INDEX idx_audit_type (audit_type),
    INDEX idx_timestamp (timestamp)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ================================================
-- TABLA 16: sales_analytics - Análisis de Ventas
-- ================================================
CREATE TABLE IF NOT EXISTS sales_analytics (
    id INT AUTO_INCREMENT PRIMARY KEY,
    fecha DATE NOT NULL,
    periodo VARCHAR(20) NOT NULL,
    total_ventas DECIMAL(10,2) DEFAULT 0.00,
    total_transacciones INT DEFAULT 0,
    ticket_promedio DECIMAL(10,2) DEFAULT 0.00,
    productos_vendidos INT DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    UNIQUE KEY unique_fecha_periodo (fecha, periodo),
    INDEX idx_fecha (fecha),
    INDEX idx_periodo (periodo)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ================================================
-- TABLA 17: top_products - Productos Más Vendidos
-- ================================================
CREATE TABLE IF NOT EXISTS top_products (
    id INT AUTO_INCREMENT PRIMARY KEY,
    product_id INT NOT NULL,
    periodo VARCHAR(20) NOT NULL,
    fecha_inicio DATE NOT NULL,
    fecha_fin DATE NOT NULL,
    cantidad_vendida INT NOT NULL,
    total_vendido DECIMAL(10,2) NOT NULL,
    ranking INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE,
    INDEX idx_product_id (product_id),
    INDEX idx_periodo (periodo),
    INDEX idx_ranking (ranking)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;