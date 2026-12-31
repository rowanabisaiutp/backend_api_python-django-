# Backend API POS — Django

Backend / API REST para un **sistema de punto de venta (POS)** llamado **SEENVE POS**: gestiona usuarios administradores, cajeros, licencias de activación del POS, productos (con campos para farmacia, abarrotes y tienda general) y ventas. Está hecho con **Django 5.2** y **MySQL**, y se autentica con **JWT**.

> Este repositorio contiene **solo el backend (API)**. La versión anterior de este README describía una aplicación completa en Flutter; la app cliente, la interfaz gráfica y módulos como caja, reportes o respaldos **no están en este repositorio**.

---

## 1. Explicación no técnica

### ¿Qué es y para qué sirve?

Es el "cerebro" de un punto de venta: un servicio web al que se conecta una aplicación (por ejemplo, la caja de una tienda) para **registrar usuarios, activar licencias, administrar el catálogo de productos y guardar las ventas**. No tiene pantallas propias para el público: se usa a través de peticiones HTTP (una API) y del panel de administración de Django.

### ¿Qué permite hacer?

| Área | Qué hace |
|---|---|
| **Administradores** | Registro con datos de la tienda (nombre, RFC, dirección, tipo de tienda: farmacia, abarrotes o general), inicio/cierre de sesión y perfil |
| **Licencias** | Al registrar un administrador se genera una clave de 16 caracteres (formato `XXXX-XXXX-XXXX-XXXX`); el POS se verifica y activa con esa clave |
| **Cajeros** | Un administrador puede crear, listar, consultar, actualizar, cambiar de tipo de tienda y eliminar cajeros (con turno, estado, salario, etc.); el cajero inicia sesión con su usuario y su código de cajero |
| **Productos** | Alta, consulta, búsqueda/filtros, edición y baja de productos con muchos campos: precio, stock, stock mínimo, categoría, código de barras, marca, proveedor, datos fiscales SAT y campos farmacéuticos (COFEPRIS, lote, caducidad, principio activo, receta, etc.) |
| **Ventas** | Registrar ventas con varios productos, método de pago, descuentos e impuestos; consultar ventas por venta, con filtros (vendedor, estado, fechas) o por cajero |
| **Generador de licencias** | Endpoints para generar claves al azar en lote y validar el formato de una clave |

### ¿Qué NO incluye (aunque el README anterior lo mencionaba)?

- No hay **caja** (apertura/cierre/corte), **reportes**, **backup**, **impresoras** ni gestión de **clientes** por API (existe el modelo de cliente en la base, pero no tiene endpoints).
- No hay app Flutter ni interfaz web: solo la API.
- Al crear una venta **no se descuenta el stock** ni se recalculan los totales en el servidor: los importes y cantidades los envía quien llama a la API.
- El login de cajeros **no entrega un token**: devuelve los datos del cajero, pero no sirve para autenticarse después en los endpoints protegidos.
- No hay pruebas automáticas ni configuración de despliegue (Docker, CI, etc.).

### Avisos importantes de seguridad

- **No lo expongas a internet tal como está**: tiene `DEBUG = True`, claves y contraseñas de base de datos escritas en el código, CORS abierto a cualquier origen y `SECRET_KEY` de desarrollo.
- El registro de administradores **guarda la contraseña en texto plano** en el campo `password_hash` (además de la contraseña cifrada de Django).
- Al cerrar sesión o renovar el token, **los tokens anteriores no quedan realmente invalidados**.
- Cualquier usuario autenticado (no solo un administrador) puede crear ventas y administrar productos.
- Los endpoints para generar licencias al azar **no las guardan en la base de datos** y, por una inconsistencia de rutas, requieren token aunque su código no lo pida.

---

## 2. Resumen técnico

### Stack

| Capa | Tecnología |
|---|---|
| Lenguaje / framework | **Python** + **Django 5.2.7** (proyecto `adminpos`, apps en `src/apps/`) |
| Base de datos | **MySQL** (`ENGINE: mysql.connector.django`, BD `admin_pos` en `localhost:3306`) |
| Autenticación | **JWT** con `djangorestframework-simplejwt` + middleware propio (`JWTMiddleware`) y `PyJWT` para decodificar |
| Librerías declaradas en `INSTALLED_APPS` | `djangorestframework`, `rest_framework_simplejwt`, `django-cors-headers` |
| API | Vistas función de Django que devuelven `JsonResponse` (no se usan `APIView`/ViewSets de DRF; DRF solo aporta los tokens) |
| Dependencias | **No hay `requirements.txt`**; según imports y settings: Django 5.2.7, djangorestframework, djangorestframework-simplejwt, django-cors-headers, mysql-connector-python, PyJWT |

### Estructura del proyecto

```
.
├── manage.py                       # DJANGO_SETTINGS_MODULE = adminpos.settings
├── adminpos/
│   ├── settings.py                 # Settings reales (apps, MySQL, JWT, CORS)
│   └── urls.py                     # /admin/, /users/, /sales/ y licencias en la raíz
├── src/
│   ├── apps/
│   │   ├── users/                  # Users (usuario custom), Cajero; login, JWT, CRUD y licencias de usuario
│   │   │   ├── models.py           # Users, Cajero
│   │   │   ├── forms.py            # AdminRegistrationForm, UserLoginForm, CajeroRegistrationForm
│   │   │   ├── views.py            # ~1,750 líneas con todos los endpoints de usuarios/cajeros/licencias
│   │   │   ├── urls.py
│   │   │   └── migrations/         # 0001 … 0009
│   │   ├── sales/                  # Product, Sale, SaleItem, Client; ventas y productos
│   │   │   ├── models.py
│   │   │   ├── views.py            # Ventas
│   │   │   ├── views_products.py   # CRUD de productos
│   │   │   ├── forms.py            # Formularios (definidos, no usados por las vistas)
│   │   │   ├── urls.py
│   │   │   └── migrations/         # 0001, 0002
│   │   └── license/                # License + generador de claves
│   │       ├── models.py           # License
│   │       ├── views.py            # info, generate, validate
│   │       ├── signals.py          # Crea License al registrarse un admin (post_save de Users)
│   │       ├── apps.py             # ready() registra signals
│   │       ├── urls.py
│   │       └── migrations/         # 0001
│   ├── core/settings.py            # Copia suelta de la config de BD; NO se usa
│   ├── middleware/jwt_middleware.py
│   └── utils/
│       ├── jwt_utils.py            # JWTManager: generar, verificar, blacklistear
│       └── license_generator.py    # Claves aleatorias de 16 caracteres A-Z + 0-9
├── api/                            # App scaffold (models/views/admin/tests vacíos); NO está instalada
├── db.sql                          # Esquema SQL legacy (MySQL) — no coincide con las migraciones
├── db.sqlite3                      # SQLite versionado — no se usa (la BD configurada es MySQL)
├── ADD_TIPO_TIENDA_TO_SELLERS.sql  # ALTER TABLE sobre tabla `sellers` inexistente en los modelos
├── API_USERS_EJEMPLOS.json         # Ejemplos de peticiones/respuestas de usuarios
├── API_MY_CAJEROS_EJEMPLO.json     # Ejemplo de /users/cajeros/my/
├── package-lock.json               # Lockfile de Node sin package.json; residual
└── README.md
```

### Configuración y autenticación

- **Settings:** `adminpos/settings.py`. `AUTH_USER_MODEL = 'users.Users'`; `LANGUAGE_CODE = 'en-us'`, `TIME_ZONE = 'UTC'`.
- **JWT (`SIMPLE_JWT`):** `access` de 60 minutos, `refresh` de 7 días, algoritmo HS256 firmado con `SECRET_KEY`; claims personalizados `user_id`, `username`, `email`, `rol`, `full_name`.
- **Middleware propio (`src/middleware/jwt_middleware.py`):** intercepta todas las peticiones salvo las rutas exentas y exige `Authorization: Bearer <token>`; si el token es válido carga el usuario en `request.user`.
  - **Rutas exentas:** `/users/login/`, `/users/cajeros/login/`, `/users/admin/register/`, `/users/verify/license/`, `/users/activate/pos/`, `/admin/`, `/static/`, `/media/`.
  - Todo lo demás (incluidos `/users/refresh/`, `/users/logout/`, `/users/list/`, `/sales/...`, `/api/generate/`, `/api/validate/`) requiere token.
- **Login de usuarios (`POST /users/login/`):** body `{ "username", "password" }` → `authenticate()` de Django; devuelve tokens + datos del usuario. En el registro de administrador el `username` se asigna igual al correo.
- **Login de cajeros (`POST /users/cajeros/login/`):** body `{ "username", "codigo_cajero" }`; **sin contraseña y sin JWT**; solo devuelve los datos del cajero si su `estado` es `activo`.
- **Permisos por rol:** las operaciones sobre usuarios y cajeros verifican `user.is_admin()` (`rol == 'admin'`). Las ventas y productos solo verifican que exista un JWT válido, sin comprobar el rol.

### Endpoints

#### Usuarios y licencias de usuario (`/users/`)

| Método | Ruta | Auth | Descripción |
|---|---|---|---|
| `POST` | `/users/login/` | Pública | Login de usuario; devuelve `tokens` y `user` |
| `POST` | `/users/cajeros/login/` | Pública | Login de cajero con `username` + `codigo_cajero` (sin tokens) |
| `POST` | `/users/refresh/` | Bearer | Renueva tokens usando `refresh` en el body (ver limitaciones) |
| `POST` | `/users/logout/` | Bearer | Intenta invalidar el token y responde despedida |
| `POST` | `/users/admin/register/` | Pública | Registra administrador + datos de tienda; genera `license_key` de 16 caracteres |
| `GET` | `/users/admin/profile/` | Bearer | Perfil del usuario autenticado y su licencia activa (`@login_required` + usuario del JWT) |
| `GET` | `/users/verify/license/?license_key=...` | Pública | Comprueba si la clave existe en `Users.license_key` y si está activada en `License` |
| `POST` | `/users/activate/pos/` | Pública | Body `{ "license_key" }`; crea (o reutiliza) el registro `License` activo por 1 año |
| `POST` | `/users/test/license/` | Bearer | Endpoint de prueba: crea una licencia nueva para el último usuario registrado |
| `POST` | `/users/cajeros/create/` | Bearer admin | Crea cajero (`CajeroRegistrationForm`) |
| `GET` | `/users/cajeros/list/` | Bearer admin | Lista todos los cajeros |
| `GET` | `/users/cajeros/my/` | Bearer admin | Lista los cajeros creados por el admin autenticado |
| `GET` | `/users/cajeros/list-by-tipo-tienda/?tipo_tienda=` | Bearer admin | Filtra cajeros por `general`, `farmacia` o `abarrotes` |
| `GET` | `/users/cajeros/<id>/` | Bearer admin | Detalle de un cajero |
| `PUT`/`PATCH` | `/users/cajeros/<id>/update/` | Bearer admin | Actualiza campos del cajero (valida `tipo_tienda` y correo único) |
| `GET` | `/users/cajeros/<id>/tipo-tienda/` | Bearer admin | Consulta el tipo de tienda del cajero |
| `PUT` | `/users/cajeros/<id>/tipo-tienda/update/` | Bearer admin | Cambia solo el `tipo_tienda` |
| `DELETE` | `/users/cajeros/<id>/delete/` | Bearer admin | Elimina un cajero |
| `GET` | `/users/list/` | Bearer admin | Lista todos los usuarios |
| `GET` | `/users/<id>/` | Bearer admin | Detalle de un usuario |
| `PUT`/`PATCH` | `/users/<id>/update/` | Bearer admin | Actualiza usuario (datos personales, rol, correo, configuración de tienda) |
| `DELETE` | `/users/<id>/delete/` | Bearer admin | Elimina usuario (no permite eliminar al propio usuario autenticado) |

#### Licencias (sin prefijo, montadas en la raíz)

| Método | Ruta | Auth | Descripción |
|---|---|---|---|
| `GET` | `/` | Bearer (middleware) | JSON informativo; menciona `/license/api/generate/` y `/license/api/validate/`, pero **esas no son las rutas reales** |
| `POST` | `/api/generate/` | Bearer (middleware) | Body `{ "count": 1..100 }`; genera claves aleatorias de 16 caracteres y las devuelve formateadas, **sin guardarlas en BD** |
| `POST` | `/api/validate/` | Bearer (middleware) | Body `{ "license": "..." }`; valida solo el **formato** (16 alfanuméricos en mayúsculas, ignorando guiones), no consulta la BD |

#### Ventas y productos (`/sales/`)

| Método | Ruta | Auth | Descripción |
|---|---|---|---|
| `POST` | `/sales/create/` | Bearer | Crea una venta (`cliente_id`, `vendedor_id`, `caja_id`, totales, `metodo_pago`, `estado`, `observaciones`, `items[]`); genera `folio` `VENT-AAAAMMDDHHMMSS-XXXXXX` |
| `GET` | `/sales/list/` | Bearer | Lista ventas; filtros opcionales `vendedor_id`, `estado`, `fecha_desde`, `fecha_hasta` |
| `GET` | `/sales/<id>/` | Bearer | Detalle de venta con sus ítems |
| `GET` | `/sales/cajeros/<vendedor_id>/ventas/` | Bearer | Ventas de un vendedor/cajero |
| `POST` | `/sales/products/create/` | Bearer | Crea producto (solo acepta campos válidos del modelo) |
| `GET` | `/sales/products/list/` | Bearer | Lista productos; filtros `activo`, `categoria` y `search` (nombre, código o marca) |
| `GET` | `/sales/products/<id>/` | Bearer | Detalle de producto (incluye `stock_bajo`, fechas y campos farmacéuticos) |
| `PUT`/`PATCH` | `/sales/products/<id>/update/` | Bearer | Actualiza producto (asigna cualquier atributo existente del modelo) |
| `DELETE` | `/sales/products/<id>/delete/` | Bearer | Elimina producto (en cascada elimina sus `SaleItem` por `on_delete=CASCADE`) |

> Respuestas uniformes: `{ "success": true|false, ... }`; errores con códigos como `MISSING_TOKEN`, `NOT_ADMIN`, `INVALID_CREDENTIALS`, `PRODUCT_NOT_FOUND`, `SERVER_ERROR`, etc.

### Modelo de datos

| Modelo | Tabla | Campos relevantes |
|---|---|---|
| `Users` (extiende `AbstractUser`) | `users_users` | `user_id` PK, `username`, `nombre`, `apellido`, `correo` (único), `password_hash`, `rol` (`cajero`/`admin`/`supervisor`), `activo`, `fecha_registro`, `ultimo_login`, `license_key` (único, 16), `tipo_tienda` (`farmacia`/`abarrotes`/`general`), `nombre_tienda`, `telefono_tienda`, `direccion_tienda`, `rfc_tienda`, `clave_interior`, `codigo_postal` |
| `Cajero` | `users_cajero` | `cajero_id` PK, `codigo_cajero` (único), `nombre`, `apellido`, `username` (único), `correo` (único), `telefono`, `direccion`, `fecha_nacimiento`, `tipo_tienda`, `turno` (`matutino`/`vespertino`/`nocturno`/`mixto`), `estado` (`activo`/`inactivo`/`suspendido`), `salario_base`, `fecha_contratacion`, `fecha_creacion`, `creado_por` FK `Users`, `notas` |
| `License` | `license_license` | `license_key` (único, 16), `user` FK, `status` (`active`/`inactive`/`expired`/`revoked`), `generated_at`, `expires_at`, `last_used`, `notes` |
| `Product` | `products` | 60+ campos: `nombre`, `codigo` (único), `precio`, `stock`, `min_stock`, `categoria`, `store_type_id`, datos farmacéuticos (`registro_sanitario_cofepris`, `numero_lote`, `fecha_caducidad`, `laboratorio`, `principio_activo`, `concentracion`, `forma_farmaceutica`, `via_administracion`, `categoria_venta`, `edad_minima`, `temperatura_almacenamiento`, `requiere_receta`), SAT (`clave_producto_sat`, `clave_unidad_sat`, `unidad_medida`), comerciales, financieros, inventario avanzado, códigos (`sku`, `ean`, `upc`, `isbn`), `activo`, `vendible`, `visible_publico`, `destacado`, `created_by`, `updated_by`, `created_at`, `updated_at` |
| `Sale` | `sales` | `folio` (único), `fecha_venta`, `subtotal`, `impuestos`, `descuento`, `total`, `metodo_pago` (`efectivo`/`tarjeta`/`transferencia`/`cheque`), `estado` (`completada`/`cancelada`/`pendiente`), `cliente` FK, `vendedor_id`, `caja_id`, `observaciones` |
| `SaleItem` | `sale_items` | `sale` FK (`related_name='items'`), `product` FK, `cantidad`, `precio_unitario`, `descuento`, `impuesto`, `subtotal`, `total` |
| `Client` | `clients` | `codigo_cliente`, `nombre`, `apellidos`, `email`, `telefono`, `direccion`, `rfc`, `tipo_cliente` (`regular`/`VIP`), `puntos_fidelidad`, `activo`, `notas` — **sin endpoints** |

### Flujo de licencias

1. Al registrarse un admin (`/users/admin/register/`), el formulario genera una clave aleatoria de 16 caracteres y la guarda en `Users.license_key`.
2. Además, la señal `post_save` de `Users` (`src/apps/license/signals.py`) crea un registro en `License` con **otra** clave aleatoria distinta y expiración a 1 año. Esto deja dos claves: la del usuario (`Users.license_key`) y la generada por la señal.
3. `/users/verify/license/` busca la clave en `Users.license_key` y comprueba si existe un `License` con esa misma clave (que no es el creado por la señal).
4. `/users/activate/pos/` busca la clave en `Users.license_key`; si no hay `License` con esa clave, lo crea activo por 1 año; si ya existe, responde "POS ya activado anteriormente".
5. `/api/generate/` y `/api/validate/` son utilitarios independientes: el primero genera claves sueltas sin persistirlas; el segundo solo valida el formato.

### Limitaciones técnicas y de seguridad

- **Blacklist de JWT no operativa:** `rest_framework_simplejwt.token_blacklist` no está en `INSTALLED_APPS`, y `/users/logout/` intenta blacklistear un *access token* como si fuera refresh (`RefreshToken(token)` falla y la función devuelve `False` sin error). Los tokens siguen siendo válidos hasta expirar.
- **Renovación incómoda:** `/users/refresh/` no está exento en `JWTMiddleware`, así que exige un `access` vigente en el header; un access expirado no se puede renovar.
- **Sin distinción de tipo de token:** `JWTManager.verify_token()` solo decodifica y lee `user_id`, por lo que un refresh token sirve como Bearer y un access token sirve en `/users/refresh/`.
- **Contraseña en texto plano:** `AdminRegistrationForm.save()` asigna `user.password_hash = password1` (o la contraseña temporal) sin cifrar.
- **Inconsistencia `activo` vs `is_active`:** login y middleware comprueban `is_active`; la API expone y actualiza `activo`.
- **Ventas:** `create_sale` confía en los totales enviados por el cliente, no valida stock ni lo descuenta, no usa `transaction.atomic()` y no tiene endpoints de actualización/anulación. `caja_id` es un entero libre.
- **Productos:** `update_product` hace `setattr` sobre cualquier atributo existente; `create_product` no valida reglas de negocio; el campo `store_type_id` no se filtra en listados; `client` no tiene API.
- **Configuración de producción ausente:** `DEBUG = True`, `ALLOWED_HOSTS = []`, `SECRET_KEY` y credenciales MySQL (`root`/`root`, BD `admin_pos`) embebidas, `CORS_ALLOW_ALL_ORIGINS = True` (junto a una lista de orígenes locales), CSRF solo con orígenes locales. Los endpoints de licencias y usuarios están marcados `@csrf_exempt`.
- **Rutas de licencias:** el JSON de la raíz anuncia `/license/api/...`, pero `adminpos/urls.py` incluye `src.apps.license.urls` en `''`, por lo que las rutas reales son `/api/generate/` y `/api/validate/`.

### Ejecución local

No hay `requirements.txt`; las dependencias se instalan a mano:

```bash
pip install "Django==5.2.7" djangorestframework djangorestframework-simplejwt django-cors-headers mysql-connector-python PyJWT
```

1. Crear en MySQL la base `admin_pos` (o ajustar credenciales en `adminpos/settings.py`).
2. Aplicar migraciones y arrancar:

```bash
python manage.py migrate
python manage.py runserver
# API en http://localhost:8000
```

- No hay fixtures ni datos de ejemplo; el primer administrador se crea con `POST /users/admin/register/` (o con `createsuperuser` para el admin de Django en `/admin/`, donde no hay modelos registrados).
- Ejemplos de peticiones y respuestas en `API_USERS_EJEMPLOS.json` y `API_MY_CAJEROS_EJEMPLO.json`.
- `db.sql`, `db.sqlite3`, `package-lock.json` y `src/core/settings.py` **no se usan** en la ejecución actual.

### Despliegue y mantenimiento

- **No hay** `Dockerfile`, workflow de CI/CD ni configuración de servidor (WSGI/ASGI están los generados por Django: `adminpos/wsgi.py`, `adminpos/asgi.py`). Para producción habría que: usar variables de entorno, `DEBUG = False`, `ALLOWED_HOSTS`, CORS restringido, `SECRET_KEY` y credenciales seguras, y un servidor WSGI/ASGI (Gunicorn/Uvicorn) detrás de Nginx.
- **Limpieza pendiente:** eliminar `src/core/settings.py` (duplicado sin uso), la app `api/` (no instalada), `db.sql`, `db.sqlite3`, `package-lock.json`, `ADD_TIPO_TIENDA_TO_SELLERS.sql` (apunta a una tabla `sellers` inexistente) y los 41 archivos `__pycache__/*.pyc` versionados; añadir `.gitignore` y `requirements.txt`; agregar tests reales (hoy `api/tests.py` es un stub de una app no instalada).
- **Documentación:** el repositorio no incluye archivo `LICENSE`; es un proyecto privado.

**Licencia:** sin archivo de licencia en el repositorio (proyecto privado).
