-- ================================================
-- Script SQL para agregar campo 'tipo_tienda' a tabla 'sellers'
-- ================================================

-- Paso 1: Agregar la columna 'tipo_tienda' con ENUM
ALTER TABLE sellers
ADD COLUMN tipo_tienda ENUM('general', 'farmacia', 'abarrotes') DEFAULT 'general' AFTER fecha_nacimiento;

-- Paso 2: Agregar índice para búsquedas rápidas (opcional)
ALTER TABLE sellers ADD INDEX idx_tipo_tienda (tipo_tienda);

-- Verificar que el campo se agregó correctamente:
DESCRIBE sellers;

-- O también puedes usar:
-- SHOW COLUMNS FROM sellers;

-- ================================================
-- Si necesitas eliminar el campo (para reiniciar):
-- ================================================
-- ALTER TABLE sellers DROP COLUMN tipo_tienda;

