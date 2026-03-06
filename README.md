# 🏥 ConsultorioApp API REST — Guía Educativa
## API de Gestión de Consultas Médicas

## 📖 Índice
1. [Caso de Uso: Historia del Consultorio](#caso-de-uso-historia-del-consultorio)
2. [Especificación de Requisitos](#especificación-de-requisitos)
3. [Descripción General](#descripción-general)
4. [Conceptos de Arquitectura de Software](#conceptos-de-arquitectura-de-software)
5. [Librerías Python y su Función](#librerías-python-y-su-función)
6. [Estructura del Proyecto](#estructura-del-proyecto)
7. [Guía Rápida — Puesta en Marcha](#guía-rápida--puesta-en-marcha-paso-a-paso)
8. [Endpoints de la API](#endpoints-de-la-api)
9. [Validaciones Implementadas](#validaciones-implementadas)
10. [Patrones de Diseño Utilizados](#patrones-de-diseño-utilizados)
11. [Ejercicios Prácticos para Estudiantes](#ejercicios-prácticos-para-estudiantes)

---

## 🏢 Caso de Uso: Historia del Consultorio

### El Contexto

**Consultorio MediPlus** es un consultorio médico familiar ubicado en el centro de la ciudad, con más de 15 años atendiendo pacientes. Comenzó con un solo médico y, gracias a su excelente servicio, ha crecido hasta tener 4 especialistas y más de **500 pacientes registrados**.

La directora, la Dra. Martínez, ha gestionado todo con métodos tradicionales:
- **Fichas en papel** para registrar cada consulta
- **Agenda física** para citas y horarios
- **Archivos manuales** con historiales clínicos
- **Llamadas telefónicas** para confirmar citas
- **Cálculos a mano** para facturación

### El Punto de Inflexión

En 2025, la Dra. Martínez descubrió que una **API REST** podría digitalizar su consultorio. Se dio cuenta de que:

1. **Pérdida de información:** No encontraba historiales de pacientes antiguos
2. **Ineficiencia:** Agendar citas era un proceso lento y propenso a errores
3. **Errores en cobros:** Se olvidaban de registrar pagos
4. **Falta de trazabilidad:** No sabía qué médico atendía más pacientes
5. **Pacientes frustrados:** No podían consultar su historial fácilmente

### La Decisión

La Dra. Martínez decidió **invertir en un sistema digital** para:
- ✅ Registrar consultas de forma ordenada y consistente
- ✅ Consultar historial de pacientes en tiempo real
- ✅ Gestionar estados de consultas (pendiente, en curso, completada, cancelada)
- ✅ Controlar facturación con costos precisos
- ✅ Identificar pacientes únicos por DNI

---

## 📋 Especificación de Requisitos

### Requisitos de Datos (Tabla: `consultorio`)

```sql
CREATE TABLE consultorio (
  id INT UNSIGNED AUTO_INCREMENT,                           -- PK, campo automático
  paciente_nombre VARCHAR(100) NOT NULL,                    -- Validación de texto
  paciente_dni VARCHAR(20) NOT NULL,                        -- UNIQUE → forzar 409 Conflict
  medico_nombre VARCHAR(100) NOT NULL,                      -- Validación regex (Dr./Dra.)
  fecha_consulta DATETIME NOT NULL,                         -- Validación lógica (rango)
  motivo_consulta VARCHAR(255) NOT NULL,                    -- Longitud mínima (10 chars)
  diagnostico TEXT NULL,                                    -- Campo opcional
  estado ENUM('pendiente','en_curso','completada','cancelada')
         NOT NULL DEFAULT 'pendiente',                      -- Validación controlada
  costo DECIMAL(10,2) NOT NULL,                             -- Validación numérica (>= 0)
  creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP,            -- Campo automático

  CONSTRAINT pk_consultorio PRIMARY KEY (id),
  CONSTRAINT uq_consultorio_dni UNIQUE (paciente_dni)
);
```

### Requisitos de Validación (Reglas de Negocio)

| Campo | Tipo de Validación | Ejemplo válido | Ejemplo inválido |
|-------|-------------------|----------------|------------------|
| **paciente_nombre** | Validación texto (solo letras, espacios, tildes) | `"Juan Pérez"` | `"Juan123"`, `""` |
| **paciente_dni** | UNIQUE → Forzar 409 Conflict | `"12345678A"` | DNI duplicado → 409 |
| **medico_nombre** | Validación regex (`Dr./Dra.` + nombre) | `"Dr. García López"` | `"García"`, `"Doctor García"` |
| **fecha_consulta** | Validación lógica (rango ±1 año) | `"2026-03-15T10:00:00"` | Fecha > 1 año futuro |
| **motivo_consulta** | Longitud mínima (≥ 10 chars) | `"Dolor de cabeza persistente"` | `"Dolor"` (< 10) |
| **diagnostico** | Campo opcional | `"Migraña tensional"` o `null` | — |
| **estado** | Validación controlada (ENUM) | `"pendiente"`, `"completada"` | `"activo"`, `"finalizado"` |
| **costo** | Validación numérica (≥ 0) | `45.00`, `0` | `-5.00` |
| **id** | Campo automático (PK) | Auto-generado | — |
| **creado_en** | Campo automático (TIMESTAMP) | Auto-generado | — |

### Requisitos Funcionales de la API

1. ✅ **Crear consulta**: Validar datos antes de insertar, forzar 409 si DNI duplicado
2. ✅ **Leer todas**: Retornar lista de consultas con formato JSON
3. ✅ **Leer por ID**: Retornar consulta específica o error 404
4. ✅ **Actualizar**: Modificar consulta existente con validaciones
5. ✅ **Eliminar**: Borrar consulta de la base de datos
6. ✅ **Manejo de errores**: Respuestas HTTP adecuadas (200, 201, 404, 409, 422, 500)

### Requisitos Técnicos

- **Tecnología:** FastAPI (Python 3.10+)
- **Base de datos:** MySQL / MariaDB
- **Validación:** Pydantic v2
- **Servidor:** Uvicorn (ASGI)
- **Patrón:** Arquitectura en capas (API → Lógica → Datos → BD)
- **ORM:** ❌ **NO se usa ORM** — SQL puro con `mysql-connector-python`

---

## 🎯 Descripción General

**ConsultorioApp** es una API REST que permite gestionar consultas médicas con operaciones CRUD (Create, Read, Update, Delete) completas. Es un proyecto **educativo** que implementa buenas prácticas de desarrollo de software.

**Dominio de negocio:** Gestión de consultas médicas en un consultorio.

**Tecnologías principales:**
- **Backend:** FastAPI (Python moderno y de alto rendimiento)
- **Base de datos:** MariaDB/MySQL (relacional, **sin ORM** — SQL directo)
- **Servidor ASGI:** Uvicorn (servidor asincrónico)
- **Validación:** Pydantic v2 (validación declarativa con `Field()` y `@field_validator`)
- **Driver MySQL:** `mysql-connector-python` (driver oficial de Oracle)

### ¿Por qué SIN ORM?

Este proyecto utiliza **SQL puro** (raw SQL) en lugar de un ORM como SQLAlchemy. Esto significa:

| Aspecto | Sin ORM (este proyecto) | Con ORM |
|---------|------------------------|---------|
| **Queries** | SQL escrito a mano | Generado automáticamente |
| **Control** | Total sobre cada query | Abstracción del motor |
| **Aprendizaje** | Entiendes SQL real | Dependes del ORM |
| **Complejidad** | Más código manual | Menos código |
| **Rendimiento** | Optimización directa | Overhead del ORM |

**Ventaja educativa:** Aprenderás exactamente qué sucede en cada operación de BD.

---

## 🏗️ Conceptos de Arquitectura de Software

### 1. **Arquitectura en Capas (Layered Architecture)**

```
┌─────────────────────────────────────────────────────┐
│  Capa de Presentación (API REST)                    │
│  Archivos: app/main.py                              │
│  - Define endpoints (@app.get, @app.post, etc.)     │
│  - Maneja requests/responses HTTP                   │
│  - Captura errores (409 Conflict, 404 Not Found)    │
└─────────────────────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────┐
│  Capa de Lógica de Negocio (Modelos)                │
│  Archivos: app/main.py (Pydantic models)            │
│  - ConsultaBase: validaciones comunes               │
│  - ConsultaCreate / ConsultaUpdate: para CRUD       │
│  - Consulta: modelo de respuesta completo           │
│  - Validadores con @field_validator                 │
└─────────────────────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────┐
│  Capa de Acceso a Datos (Data Access Layer)         │
│  Archivos: app/database.py                          │
│  - fetch_all_consultas()                            │
│  - fetch_consulta_by_id(id)                         │
│  - insert_consulta(...)                             │
│  - update_consulta(...)                             │
│  - delete_consulta(id)                              │
│  → SQL puro (sin ORM)                               │
└─────────────────────────────────────────────────────┘
                         ↓
┌─────────────────────────────────────────────────────┐
│  Capa de Persistencia (Base de Datos)               │
│  Archivos: docs/init_db.sql                         │
│  - Tabla: consultorio                               │
│  - Motor: MariaDB / MySQL                           │
└─────────────────────────────────────────────────────┘
```

### 2. **Patrón Repository** (sin ORM)

El archivo `database.py` implementa el **patrón Repository**, encapsulando toda la lógica de acceso a datos con **SQL puro**:

```python
# Funciones que abstraen las operaciones de BD — SQL directo
fetch_all_consultas()           # SELECT * FROM consultorio
fetch_consulta_by_id(id)        # SELECT * FROM consultorio WHERE id = ?
insert_consulta(...)            # INSERT INTO consultorio VALUES (...)
update_consulta(id, ...)        # UPDATE consultorio SET ... WHERE id = ?
delete_consulta(id)             # DELETE FROM consultorio WHERE id = ?
```

**Beneficios:**
- ✅ Centraliza el acceso a datos
- ✅ Facilita el cambio de BD sin modificar la lógica de negocio
- ✅ Mejora la testabilidad (se puede mockear fácilmente)
- ✅ Control total sobre las queries SQL

### 3. **Segregación de Modelos (Model Segregation)**

```python
ConsultaBase       # Modelo base con validaciones comunes (entrada)
ConsultaDB         # Para lectura desde BD (sin validaciones estrictas)
ConsultaCreate     # Para crear (sin ID ni creado_en)
ConsultaUpdate     # Para actualizar (sin ID ni creado_en)
Consulta           # Modelo de respuesta (con ID y creado_en)
```

### 4. **Validación de Datos con Pydantic**

**Nivel 1: Validaciones Declarativas con `Field()`**
```python
paciente_nombre: str = Field(min_length=2, max_length=100)
costo: float = Field(ge=0, le=99999999.99)
```

**Nivel 2: Validaciones Personalizadas con `@field_validator`**
```python
@field_validator('medico_nombre')
def validar_medico_nombre(cls, v):
    if not re.match(r'^(Dr\.|Dra\.)\s...', v):
        raise ValueError('Debe iniciar con Dr. o Dra.')
    return v
```

### 5. **RESTful API Design**

| Método | Endpoint | Status | Idempotente |
|--------|----------|--------|-------------|
| GET | `/consultas` | 200 | ✓ |
| GET | `/consultas/{id}` | 200 / 404 | ✓ |
| POST | `/consultas` | **201** / **409** | ✗ |
| PUT | `/consultas/{id}` | 200 / 404 / **409** | ✓ |
| DELETE | `/consultas/{id}` | 200 / 404 | ✓ |

---

## 📦 Librerías Python y su Función

| Librería | Versión | Función |
|----------|---------|---------|
| **FastAPI** | 0.128.0 | Framework web para crear la API REST |
| **Pydantic** | 2.12.5 | Validación de datos y serialización |
| **Uvicorn** | 0.40.0 | Servidor ASGI ultrarrápido |
| **mysql-connector-python** | 9.5.0 | Driver oficial para MySQL/MariaDB (SQL puro) |
| **python-dotenv** | 1.2.1 | Carga variables de entorno desde `.env` |
| **Starlette** | 0.50.0 | Base interna de FastAPI (routing, middleware) |

> **Nota:** Este proyecto **NO usa ORM** (como SQLAlchemy). Toda la interacción con la BD se hace con SQL puro a través de `mysql-connector-python`.

---

## 📁 Estructura del Proyecto

```
ConsultorioApp/
├── app/
│   ├── __init__.py              # Marca el directorio como paquete Python
│   ├── main.py                  # 🎯 Endpoints de la API (FastAPI) + Modelos Pydantic
│   └── database.py              # 🗄️ Funciones CRUD (Repository Pattern — SQL puro)
│
├── docs/
│   └── init_db.sql              # 📜 Script de inicialización de BD
│
├── tests/
│   ├── __init__.py
│   ├── test_get_connection.py   # Test de conexión a BD
│   ├── test_fetch_all_consultas.py
│   ├── test_fetch_consulta_by_id.py
│   ├── test_insert_consulta.py
│   ├── test_update_consulta.py
│   └── test_delete_consulta.py
│
├── .env                         # 🔐 Variables de entorno (NO subir a Git)
├── requirements.txt             # 📦 Dependencias Python
└── README.md                    # 📖 Esta documentación
```

### Descripción de archivos clave:

| Archivo | Responsabilidad |
|---------|----------------|
| `app/main.py` | Endpoints de la API + Modelos Pydantic con validaciones |
| `app/database.py` | Funciones CRUD con SQL puro (sin ORM) |
| `docs/init_db.sql` | Creación de BD, tabla, datos de ejemplo y usuario |
| `tests/` | Scripts de prueba para cada operación CRUD |
| `.env` | Credenciales de BD (no se sube al repositorio) |

---

## 🚀 Guía Rápida — Puesta en Marcha (paso a paso)

> **Cada vez que abras el proyecto**, sigue estos pasos en orden desde la terminal (PowerShell/CMD) en la raíz del proyecto.

### **Paso 0: Encender MySQL (XAMPP)**
Abre **XAMPP Control Panel** y haz clic en **Start** en el módulo **MySQL**.  
Verifica que aparezca el puerto **3306** en verde.

### **Paso 1: Crear entorno virtual** *(solo la primera vez)*

```bash
# Windows
python -m venv venv

# Linux/Mac
python3 -m venv venv
```

> ⚠️ La carpeta `venv/` es el **entorno virtual** de Python (paquetes aislados).  
> El archivo `.env` es **totalmente distinto**: contiene las credenciales de conexión a la BD.  
> **No confundirlos:** `venv/` = entorno Python | `.env` = configuración de BD.

### **Paso 2: Activar el entorno virtual** *(cada vez que abras la terminal)*

```bash
# Windows (PowerShell)
venv\Scripts\activate

# Windows (CMD)
venv\Scripts\activate.bat

# Linux/Mac
source venv/bin/activate
```

> Sabrás que está activo cuando veas `(venv)` al inicio de la línea en tu terminal.

### **Paso 3: Instalar/actualizar dependencias** *(primera vez o si cambia requirements.txt)*

```bash
pip install -r requirements.txt
```

### **Paso 4: Configurar `.env`** *(solo la primera vez)*

Crear un archivo `.env` en la raíz del proyecto con las credenciales de tu BD:

```env
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=
DB_NAME=ConsultorioApp
DB_PORT=3306
```

> En XAMPP el usuario por defecto es `root` sin contraseña.

### **Paso 5: Crear la base de datos** *(solo la primera vez)*

Desde la terminal (con XAMPP MySQL encendido):

```bash
# Windows (PowerShell) — opción recomendada
Get-Content docs/init_db.sql | & "C:\xampp\mysql\bin\mysql.exe" -u root

# Windows (CMD)
"C:\xampp\mysql\bin\mysql.exe" -u root < docs/init_db.sql

# Linux/Mac
mysql -u root < docs/init_db.sql
```

> Esto crea la BD `ConsultorioApp`, la tabla `consultorio`, los 10 registros de ejemplo y el usuario de BD.

### **Paso 6: Verificar conexión**

```bash
python tests/test_get_connection.py
```

> Debes ver: `✅ Conexión OK → (1,)`

### **Paso 7: Ejecutar la API**

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### **Acceder a la API:**

| URL | Descripción |
|-----|-------------|
| http://localhost:8000/docs | 📗 **Swagger UI** — Interfaz interactiva para probar todos los endpoints |
| http://localhost:8000/redoc | 📘 **ReDoc** — Documentación de la API en formato legible |
| http://localhost:8000/consultas | 📋 Lista todas las consultas (JSON) |
| http://localhost:8000/ping | 🏓 Health check (`{"message": "pong"}`) |

> **Sí, tienes Swagger.** FastAPI lo genera automáticamente en `/docs`. Puedes crear, leer, actualizar y eliminar consultas directamente desde el navegador.

---

### 🔍 Ver la base de datos directamente

Para ver los datos en tu BD puedes usar cualquiera de estas opciones:

| Herramienta | Cómo acceder |
|-------------|-------------|
| **phpMyAdmin** (incluido en XAMPP) | Abre http://localhost/phpmyadmin → BD `ConsultorioApp` → tabla `consultorio` |
| **Terminal MySQL** | `& "C:\xampp\mysql\bin\mysql.exe" -u root -D ConsultorioApp -e "SELECT * FROM consultorio;"` |
| **Test de la app** | `python tests/test_fetch_all_consultas.py` |

---

### 🧪 Cómo ejecutar los tests

Los tests están en `tests/` y son scripts independientes que prueban cada función de `database.py` directamente contra la BD:

```bash
# Activar venv primero (si no está activo)
venv\Scripts\activate

# Test de conexión
python tests/test_get_connection.py

# Test de lectura (todas las consultas)
python tests/test_fetch_all_consultas.py

# Test de lectura por ID (pasar ID como argumento)
python tests/test_fetch_consulta_by_id.py 1

# Test de inserción (crea un registro nuevo)
python tests/test_insert_consulta.py

# Test de actualización (modifica el registro con ID 1)
python tests/test_update_consulta.py

# Test de eliminación (pasar ID como argumento)
python tests/test_delete_consulta.py 11
```

> ⚠️ Los tests de inserción/actualización/eliminación **modifican datos reales** en la BD. Si necesitas restaurar los datos de ejemplo, ejecuta de nuevo el script SQL del Paso 5.

---

### ⚡ Resumen — Comandos rápidos del día a día

```bash
# 1. Encender XAMPP MySQL (desde la GUI)
# 2. Abrir terminal en la raíz del proyecto y ejecutar:
venv\Scripts\activate                                          # Activar entorno
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000      # Iniciar API
# 3. Abrir http://localhost:8000/docs en el navegador (Swagger)
```

---

## 🔌 Endpoints de la API

### **Base URL:** `http://localhost:8000`

### 1. Health Check
```http
GET /ping
```
**Respuesta:** `{"message": "pong"}`

### 2. Listar todas las consultas
```http
GET /consultas
```
**Respuesta:** `200 OK`
```json
[
  {
    "id": 1,
    "paciente_nombre": "Juan Pérez García",
    "paciente_dni": "12345678A",
    "medico_nombre": "Dr. Carlos Mendoza",
    "fecha_consulta": "2026-03-10T09:00:00",
    "motivo_consulta": "Dolor de cabeza persistente desde hace una semana",
    "diagnostico": "Migraña tensional",
    "estado": "completada",
    "costo": 45.00,
    "creado_en": "2026-03-06T12:00:00"
  }
]
```

### 3. Obtener una consulta por ID
```http
GET /consultas/{id}
```
**Respuesta exitosa:** `200 OK` (consulta en JSON)

**Respuesta error:** `404 Not Found`
```json
{"detail": "Consulta con ID 999 no encontrada"}
```

### 4. Crear una nueva consulta
```http
POST /consultas
Content-Type: application/json
```
**Body:**
```json
{
  "paciente_nombre": "Laura Gómez Pérez",
  "paciente_dni": "99887766X",
  "medico_nombre": "Dr. Carlos Mendoza",
  "fecha_consulta": "2026-04-15T10:00:00",
  "motivo_consulta": "Dolor lumbar persistente desde hace dos semanas",
  "diagnostico": null,
  "estado": "pendiente",
  "costo": 55.00
}
```

**Respuesta exitosa:** `201 Created`

**Respuesta error DNI duplicado:** `409 Conflict`
```json
{"detail": "Ya existe una consulta con el DNI '99887766X' (Conflict)"}
```

### 5. Actualizar una consulta
```http
PUT /consultas/{id}
Content-Type: application/json
```
**Body:** (misma estructura que POST)

**Respuesta:** `200 OK` (consulta actualizada)

### 6. Eliminar una consulta
```http
DELETE /consultas/{id}
```
**Respuesta:** `200 OK`
```json
{"mensaje": "Consulta eliminada exitosamente", "id": 1}
```

---

## ✅ Validaciones Implementadas

### Resumen por campo

| Campo | Tipo de Validación | Implementación | Código HTTP Error |
|-------|-------------------|----------------|-------------------|
| `paciente_nombre` | Validación texto | `@field_validator` + regex `[a-zA-ZáéíóúñÑ\s]` | 422 |
| `paciente_dni` | Forzar 409 (UNIQUE) | `try/except IntegrityError` → 409 | **409** |
| `medico_nombre` | Validación regex | `@field_validator` + regex `^(Dr\.\|Dra\.)\s...` | 422 |
| `fecha_consulta` | Validación lógica | `@field_validator` rango ±1 año | 422 |
| `motivo_consulta` | Longitud mínima | `Field(min_length=10)` + `@field_validator` | 422 |
| `diagnostico` | Campo opcional | `Optional[str] = None` | — |
| `estado` | Validación controlada | `Literal['pendiente','en_curso','completada','cancelada']` | 422 |
| `costo` | Validación numérica | `Field(ge=0, le=99999999.99)` | 422 |
| `id` | Campo automático | PK auto-increment | — |
| `creado_en` | Campo automático | `TIMESTAMP DEFAULT CURRENT_TIMESTAMP` | — |

### Detalle de validadores personalizados

```python
# 1. Validación de texto (paciente_nombre)
@field_validator('paciente_nombre')
def validar_paciente_nombre(cls, v):
    # Solo letras, espacios y tildes
    if not re.match(r'^[a-zA-ZáéíóúÁÉÍÓÚñÑüÜ\s]+$', v):
        raise ValueError(...)

# 2. Validación regex (medico_nombre)
@field_validator('medico_nombre')
def validar_medico_nombre(cls, v):
    # Debe iniciar con "Dr." o "Dra."
    if not re.match(r'^(Dr\.|Dra\.)\s[a-zA-Z...]{2,}$', v):
        raise ValueError(...)

# 3. Validación lógica (fecha_consulta)
@field_validator('fecha_consulta')
def validar_fecha_consulta(cls, v):
    # No más de 1 año atrás ni 1 año adelante
    if v.date() < hoy - 365 días or v.date() > hoy + 365 días:
        raise ValueError(...)

# 4. Longitud mínima (motivo_consulta)
@field_validator('motivo_consulta')
def validar_motivo_consulta(cls, v):
    if len(v.strip()) < 10:
        raise ValueError(...)

# 5. Campo opcional (diagnostico)
@field_validator('diagnostico')
def validar_diagnostico(cls, v):
    # None si viene vacío
    return None if not v or not v.strip() else v.strip()

# 6. Forzar 409 Conflict (paciente_dni)
# → Se maneja en el endpoint, no en el validador:
except mysql.connector.IntegrityError:
    raise HTTPException(status_code=409, detail="DNI duplicado")
```

---

## 🎨 Patrones de Diseño Utilizados

| Patrón | Dónde se implementa | Propósito |
|--------|---------------------|-----------|
| **Repository Pattern** | `database.py` | Encapsula acceso a BD con SQL puro |
| **Data Transfer Objects (DTO)** | Modelos Pydantic | Modelos segregados por operación |
| **Layered Architecture** | Todo el proyecto | Separación clara de responsabilidades |
| **Dependency Injection** | FastAPI endpoints | FastAPI inyecta y valida automáticamente |
| **Externalized Configuration** | `.env` + `python-dotenv` | Credenciales fuera del código |

---

## 🎓 Ejercicios Prácticos para Estudiantes

### Ejercicio 1: Rastrear un POST end-to-end
1. Ve a http://localhost:8000/docs
2. Expande `POST /consultas`
3. Envía una consulta con datos válidos
4. Envía otra con el mismo DNI → observa el **409 Conflict**
5. Sigue el flujo: `main.py` → `crear_consulta()` → `database.py` → `insert_consulta()` → SQL

### Ejercicio 2: Probar validaciones
1. POST con `paciente_nombre: "Juan123"` → 422 (texto inválido)
2. POST con `medico_nombre: "García"` → 422 (falta "Dr." o "Dra.")
3. POST con `motivo_consulta: "Dolor"` → 422 (< 10 caracteres)
4. POST con `estado: "activo"` → 422 (no es un valor del ENUM)
5. POST con `costo: -5` → 422 (número negativo)

### Ejercicio 3: Entender el 409 Conflict
1. Crea una consulta con DNI `"99999999Z"`
2. Intenta crear otra consulta con el mismo DNI
3. Observa el error 409
4. Explica: ¿en qué capa se detecta el duplicado? (BD → IntegrityError → endpoint → 409)

### Ejercicio 4: Testing con los scripts
```bash
# Probar conexión
python tests/test_get_connection.py

# Listar todas las consultas
python tests/test_fetch_all_consultas.py

# Buscar una consulta por ID
python tests/test_fetch_consulta_by_id.py 1

# Insertar una consulta
python tests/test_insert_consulta.py

# Actualizar una consulta
python tests/test_update_consulta.py

# Eliminar una consulta
python tests/test_delete_consulta.py 11
```

---

## 📚 Recursos Adicionales

- [FastAPI Docs](https://fastapi.tiangolo.com/)
- [Pydantic v2 Docs](https://docs.pydantic.dev/)
- [MySQL Connector Python](https://dev.mysql.com/doc/connector-python/en/)
- [HTTP Status Codes](https://developer.mozilla.org/es/docs/Web/HTTP/Status)

---

## ✉️ Contacto

**Desarrollador:** Ivan Garzon
**Email:** ivan.garzon@alumnos.ilerna.com
**GitHub:** ivangarzonxd
**Curso:** Desarrollo de APIs REST con Python

---

**Última actualización:** 6 de marzo de 2026
**Versión:** 1.0.0

**¡Happy Coding! 🚀**
