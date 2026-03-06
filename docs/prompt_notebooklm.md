# 🎓 Prompt para NotebookLM — ConsultorioApp API REST

Copia y pega este prompt en NotebookLM después de subir como fuentes:
- El archivo `README.md` completo
- El archivo `app/main.py`
- El archivo `app/database.py`
- El archivo `docs/init_db.sql`

---

## PROMPT:

Eres un profesor universitario de Ingeniería de Software especializado en desarrollo backend con Python. Tu estudiante acaba de construir su primer proyecto real: **ConsultorioApp**, una API REST para gestionar consultas médicas de un consultorio. Necesito que analices a fondo todos los documentos fuente que te proporcioné y generes una explicación exhaustiva, pedagógica y progresiva del proyecto completo.

### ESTRUCTURA QUE DEBES SEGUIR:

**1. VISIÓN GENERAL DEL PROYECTO (El "Qué" y el "Por qué")**
- ¿Qué problema del mundo real resuelve esta aplicación?
- ¿Qué es una API REST y por qué se eligió para este caso?
- ¿Qué significa CRUD y cómo se aplica aquí con ejemplos concretos del consultorio?
- Explica el flujo completo de una petición: desde que un usuario hace clic en Swagger hasta que los datos se guardan en MySQL y la respuesta vuelve al navegador.

**2. ARQUITECTURA EN CAPAS — Explícala como si fuera un edificio**
- Capa de Presentación (`app/main.py` — endpoints FastAPI): ¿qué hace cada decorador `@app.get`, `@app.post`, `@app.put`, `@app.delete`? Explica cada endpoint del proyecto uno por uno.
- Capa de Lógica de Negocio (Modelos Pydantic en `app/main.py`): ¿por qué hay 5 modelos distintos (`ConsultaBase`, `ConsultaDB`, `ConsultaCreate`, `ConsultaUpdate`, `Consulta`)? ¿Qué patrón de diseño es este (Model Segregation)?
- Capa de Acceso a Datos (`app/database.py`): ¿qué es el patrón Repository? ¿Por qué todas las funciones SQL están separadas en su propio archivo? Explica cada función (`fetch_all_consultas`, `fetch_consulta_by_id`, `insert_consulta`, `update_consulta`, `delete_consulta`) con su SQL exacto.
- Capa de Persistencia (`docs/init_db.sql`): ¿por qué se usa MySQL/MariaDB? Explica cada campo de la tabla `consultorio`, cada constraint (PK, UNIQUE) y por qué existen.

**3. DECISIÓN ARQUITECTÓNICA CLAVE: ¿Por qué SQL puro SIN ORM?**
- ¿Qué es un ORM (SQLAlchemy) y por qué este proyecto decidió NO usarlo?
- Compara cómo se vería una misma operación con ORM vs. SQL puro
- ¿Cuáles son las ventajas educativas de escribir SQL a mano?
- ¿Cuándo conviene usar ORM y cuándo conviene SQL puro en proyectos reales?

**4. SISTEMA DE VALIDACIONES — El corazón del proyecto**
Explica cada tipo de validación implementada con ejemplos concretos de datos válidos e inválidos:
- Validación de texto con regex (`paciente_nombre` — solo letras y tildes)
- Validación regex estricta (`medico_nombre` — debe empezar con "Dr." o "Dra.")
- Validación lógica de rango (`fecha_consulta` — no más de ±1 año)
- Validación de longitud mínima (`motivo_consulta` — mínimo 10 caracteres)
- Validación numérica con Field() (`costo` — mayor o igual a 0)
- Validación controlada con Literal/ENUM (`estado` — solo 4 valores posibles)
- Campo opcional (`diagnostico` — puede ser null)
- Validación a nivel de base de datos (`paciente_dni` — UNIQUE → error 409 Conflict)
- ¿Qué diferencia hay entre `Field()` y `@field_validator`? ¿Cuándo usar cada uno?

**5. MANEJO DE ERRORES HTTP — Los códigos de estado**
Explica cada código HTTP que usa la API y cuándo se dispara exactamente:
- `200 OK` — ¿cuándo se retorna?
- `201 Created` — ¿por qué el POST usa 201 y no 200?
- `404 Not Found` — ¿qué lo dispara? Muestra el código exacto
- `409 Conflict` — ¿cómo se fuerza con el UNIQUE de paciente_dni?
- `422 Unprocessable Entity` — ¿quién lo genera (Pydantic) y por qué?
- `500 Internal Server Error` — ¿cuándo ocurre?

**6. TECNOLOGÍAS Y LIBRERÍAS — El stack completo**
Explica qué hace cada librería del `requirements.txt` y por qué fue elegida:
- FastAPI vs Flask vs Django — ¿por qué FastAPI?
- Pydantic v2 — ¿qué es y por qué es mejor que validar manualmente?
- Uvicorn — ¿qué es un servidor ASGI vs WSGI?
- mysql-connector-python — ¿por qué este driver y no PyMySQL?
- python-dotenv — ¿para qué sirve el archivo `.env`?

**7. FLUJO DE DATOS COMPLETO — Traza una petición POST de principio a fin**
Toma el ejemplo de crear una nueva consulta y explica paso a paso:
1. El usuario llena el formulario en Swagger UI
2. FastAPI recibe el JSON en el endpoint `@app.post("/consultas")`
3. Pydantic valida los datos con `ConsultaCreate` (¿qué pasa si falla?)
4. Se llama a `insert_consulta()` en `database.py`
5. Se ejecuta el INSERT SQL en MySQL
6. ¿Qué pasa si el DNI ya existe? (IntegrityError → 409)
7. Se recupera el registro recién creado con `fetch_consulta_by_id()`
8. Se mapea con `map_rows_to_consultas()` (¿por qué convertir Decimal a float?)
9. FastAPI serializa la respuesta JSON y la envía al navegador con status 201

**8. PATRONES DE DISEÑO IDENTIFICABLES**
- Patrón Repository (`database.py`)
- Model Segregation (5 modelos Pydantic)
- Layered Architecture (capas separadas)
- DTO Pattern (Data Transfer Objects con Pydantic)
- ¿Qué otros patrones podrías identificar?

**9. BUENAS PRÁCTICAS IMPLEMENTADAS**
- Separación de responsabilidades
- Variables de entorno con `.env` (nunca hardcodear credenciales)
- Manejo de conexiones con try/finally
- Validación en dos niveles (Pydantic + BD)
- Docstrings en todas las funciones
- Type hints en todo el código

**10. PREGUNTAS DE REPASO PARA EL ESTUDIANTE**
Genera 15 preguntas tipo examen (mezcla de opción múltiple, verdadero/falso, y preguntas abiertas) que cubran todos los temas anteriores. Incluye las respuestas explicadas.

### FORMATO DE SALIDA:
- Usa lenguaje claro y directo, como si explicaras a un estudiante que sabe programar en Python pero nunca ha hecho una API REST
- Incluye analogías del mundo real para cada concepto abstracto
- Cuando menciones código, cita el archivo y función exacta del proyecto
- Usa tablas comparativas cuando sea útil
- Destaca las decisiones de diseño y sus trade-offs
- El tono debe ser profesional pero accesible, no condescendiente
