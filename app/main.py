from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, field_validator
from typing import List, Optional, Annotated, Literal
from decimal import Decimal
from datetime import datetime, date, timedelta
import re
import mysql.connector

from app.database import (
    fetch_all_consultas,
    fetch_consulta_by_id,
    insert_consulta,
    update_consulta,
    delete_consulta
)

app = FastAPI(
    title="ConsultorioApp API by Ivan Garzon",
    version="1.0.0",
    description="""
## API REST para Gestión de Consultas Médicas

### Validaciones implementadas por campo:
| Campo | Validación | Error HTTP |
|-------|-----------|------------|
| `paciente_nombre` | Solo letras, espacios y tildes (2-100 chars) | 422 |
| `paciente_dni` | UNIQUE en BD — duplicado genera error | **409** |
| `medico_nombre` | Regex: debe iniciar con "Dr." o "Dra." | 422 |
| `fecha_consulta` | Rango lógico: máximo ±1 año desde hoy | 422 |
| `motivo_consulta` | Longitud mínima: 10 caracteres | 422 |
| `diagnostico` | Campo opcional (puede ser null) | — |
| `estado` | ENUM: pendiente, en_curso, completada, cancelada | 422 |
| `costo` | Numérico: ≥ 0 y ≤ 99,999,999.99 | 422 |
| `id` | PK auto-generado | — |
| `creado_en` | TIMESTAMP automático | — |
""",
    openapi_tags=[
        {"name": "Consultas", "description": "Operaciones CRUD sobre consultas médicas"},
        {"name": "Utilidades", "description": "Endpoints auxiliares"}
    ]
)


# ========================
# Modelos Pydantic
# ========================

class ConsultaBase(BaseModel):
    """Modelo base con validaciones estrictas para entrada de datos."""

    paciente_nombre: Annotated[str, Field(
        min_length=2,
        max_length=100,
        description="Nombre completo del paciente. Solo letras, espacios y tildes (sin números ni símbolos).",
        examples=["Juan Pérez García", "María López Fernández"],
        json_schema_extra={"pattern": "^[a-zA-ZáéíóúÁÉÍÓÚñÑüÜ\\s]+$"}
    )]

    paciente_dni: Annotated[str, Field(
        min_length=5,
        max_length=20,
        description="DNI único del paciente. Se normaliza a mayúsculas. Si ya existe en la BD → error 409 Conflict.",
        examples=["12345678A", "99887766X"]
    )]

    medico_nombre: Annotated[str, Field(
        min_length=4,
        max_length=100,
        pattern=r'^(Dr\.|Dra\.)\s[a-zA-ZáéíóúÁÉÍÓÚñÑüÜ\s]{2,}$',
        description="Nombre del médico. DEBE iniciar con 'Dr.' o 'Dra.' seguido del nombre completo.",
        examples=["Dr. Carlos Mendoza", "Dra. Ana Martínez"]
    )]

    fecha_consulta: Annotated[datetime, Field(
        description="Fecha y hora de la consulta. Rango permitido: máximo ±1 año desde hoy. Formato ISO 8601.",
        examples=["2026-03-15T10:00:00"]
    )]

    motivo_consulta: Annotated[str, Field(
        min_length=10,
        max_length=255,
        description="Motivo de la consulta. Mínimo 10 caracteres (se valida después de eliminar espacios).",
        examples=["Dolor de cabeza persistente desde hace una semana"]
    )]

    diagnostico: Optional[Annotated[str, Field(
        max_length=1000,
        description="Diagnóstico médico. Campo opcional — puede ser null si aún no se ha diagnosticado.",
        examples=["Migraña tensional", None]
    )]] = None

    estado: Literal['pendiente', 'en_curso', 'completada', 'cancelada'] = Field(
        default='pendiente',
        description="Estado actual de la consulta. Solo valores permitidos: pendiente | en_curso | completada | cancelada."
    )

    costo: float = Field(
        ge=0,
        le=99999999.99,
        description="Costo de la consulta en moneda local. Debe ser ≥ 0 y ≤ 99,999,999.99.",
        examples=[45.00, 60.00, 0]
    )

    # ── Validación de texto (paciente_nombre) ──
    @field_validator('paciente_nombre')
    @classmethod
    def validar_paciente_nombre(cls, v: str) -> str:
        """Solo letras, espacios y tildes."""
        v = v.strip()
        if not v:
            raise ValueError('El nombre del paciente no puede estar vacío')
        if not re.match(r'^[a-zA-ZáéíóúÁÉÍÓÚñÑüÜ\s]+$', v):
            raise ValueError('El nombre solo puede contener letras, espacios y tildes')
        return v

    # ── Validación de DNI (formato básico; unicidad → 409 en endpoint) ──
    @field_validator('paciente_dni')
    @classmethod
    def validar_paciente_dni(cls, v: str) -> str:
        """Limpia y normaliza el DNI."""
        v = v.strip().upper()
        if not v:
            raise ValueError('El DNI no puede estar vacío')
        return v

    # ── Validación regex (medico_nombre) ──
    @field_validator('medico_nombre')
    @classmethod
    def validar_medico_nombre(cls, v: str) -> str:
        """Debe iniciar con 'Dr.' o 'Dra.' seguido del nombre."""
        v = v.strip()
        if not re.match(r'^(Dr\.|Dra\.)\s[a-zA-ZáéíóúÁÉÍÓÚñÑüÜ\s]{2,}$', v):
            raise ValueError(
                'El nombre del médico debe iniciar con "Dr." o "Dra." '
                'seguido del nombre (ej: "Dr. García López")'
            )
        return v

    # ── Validación lógica (fecha_consulta) ──
    @field_validator('fecha_consulta')
    @classmethod
    def validar_fecha_consulta(cls, v: datetime) -> datetime:
        """Rango razonable: no más de 1 año atrás ni 1 año adelante."""
        hoy = date.today()
        limite_pasado = hoy - timedelta(days=365)
        limite_futuro = hoy + timedelta(days=365)
        if v.date() < limite_pasado:
            raise ValueError('La fecha no puede ser anterior a un año atrás')
        if v.date() > limite_futuro:
            raise ValueError('La fecha no puede ser posterior a un año en el futuro')
        return v

    # ── Longitud mínima (motivo_consulta) ──
    @field_validator('motivo_consulta')
    @classmethod
    def validar_motivo_consulta(cls, v: str) -> str:
        """Debe tener al menos 10 caracteres."""
        v = v.strip()
        if len(v) < 10:
            raise ValueError('El motivo de consulta debe tener al menos 10 caracteres')
        return v

    # ── Campo opcional (diagnostico) ──
    @field_validator('diagnostico')
    @classmethod
    def validar_diagnostico(cls, v: Optional[str]) -> Optional[str]:
        """None si viene vacío."""
        if v is None or v.strip() == '':
            return None
        return v.strip()


class ConsultaDB(BaseModel):
    """Modelo para lectura desde BD (sin validaciones estrictas para datos históricos)."""
    id: int
    paciente_nombre: str
    paciente_dni: str
    medico_nombre: str
    fecha_consulta: datetime
    motivo_consulta: str
    diagnostico: Optional[str] = None
    estado: str
    costo: float
    creado_en: datetime


class ConsultaCreate(ConsultaBase):
    """Modelo para crear nueva consulta (sin ID ni creado_en)."""
    pass


class ConsultaUpdate(ConsultaBase):
    """Modelo para actualizar consulta (sin ID ni creado_en)."""
    pass


class Consulta(BaseModel):
    """Modelo de respuesta completo (sin validaciones estrictas de entrada)."""
    id: int = Field(description="ID único de la consulta (PK, auto-generado)")
    paciente_nombre: str = Field(description="Nombre completo del paciente")
    paciente_dni: str = Field(description="DNI único del paciente (UNIQUE en BD)")
    medico_nombre: str = Field(description="Nombre del médico (formato Dr./Dra.)")
    fecha_consulta: datetime = Field(description="Fecha y hora de la consulta")
    motivo_consulta: str = Field(description="Motivo de la consulta (mín. 10 caracteres)")
    diagnostico: Optional[str] = Field(default=None, description="Diagnóstico médico (opcional, puede ser null)")
    estado: str = Field(description="Estado: pendiente | en_curso | completada | cancelada")
    costo: float = Field(description="Costo de la consulta (≥ 0)")
    creado_en: datetime = Field(description="Fecha de creación del registro (auto-generado)")


# ========================
# Funciones Helper
# ========================

def map_rows_to_consultas(rows: List[dict]) -> List[ConsultaDB]:
    """
    Convierte las filas del SELECT * FROM consultorio (dict)
    en objetos ConsultaDB.  Maneja conversión de Decimal → float.
    """
    consultas_db = []
    for row in rows:
        consulta_data = dict(row)

        # Convertir Decimal a float si es necesario
        if isinstance(consulta_data.get("costo"), Decimal):
            consulta_data["costo"] = float(consulta_data["costo"])

        consulta = ConsultaDB(**consulta_data)
        consultas_db.append(consulta)

    return consultas_db


# ========================
# Endpoints
# ========================

@app.get("/ping", summary="Health Check", tags=["Utilidades"])
def ping():
    """Verifica que la API está funcionando. Retorna `{"message": "pong"}`."""
    return {"message": "pong"}


@app.get("/consultas", response_model=List[Consulta],
         summary="Listar todas las consultas",
         tags=["Consultas"],
         responses={200: {"description": "Lista de consultas retornada exitosamente"}})
def listar_consultas():
    """
    Devuelve la lista completa de consultas médicas.

    - **200 OK**: Lista de consultas (puede estar vacía `[]`)
    - No requiere parámetros
    """
    rows = fetch_all_consultas()
    consultas_db = map_rows_to_consultas(rows)
    return consultas_db


@app.get("/consultas/{consulta_id}", response_model=Consulta,
         summary="Obtener consulta por ID",
         tags=["Consultas"],
         responses={
             200: {"description": "Consulta encontrada"},
             404: {"description": "Consulta no encontrada", "content": {"application/json": {"example": {"detail": "Consulta con ID 999 no encontrada"}}}}
         })
def obtener_consulta(consulta_id: int):
    """
    Devuelve una consulta específica por su ID.

    - **200 OK**: Consulta encontrada
    - **404 Not Found**: No existe consulta con ese ID
    """
    row = fetch_consulta_by_id(consulta_id)

    if not row:
        raise HTTPException(
            status_code=404,
            detail=f"Consulta con ID {consulta_id} no encontrada"
        )

    consultas_db = map_rows_to_consultas([row])
    return consultas_db[0]


@app.post("/consultas", response_model=Consulta, status_code=201,
          summary="Crear nueva consulta",
          tags=["Consultas"],
          responses={
              201: {"description": "Consulta creada exitosamente"},
              409: {"description": "DNI duplicado (UNIQUE constraint)", "content": {"application/json": {"example": {"detail": "Ya existe una consulta con el DNI '12345678A' (Conflict)"}}}},
              422: {"description": "Error de validación en los datos de entrada (Pydantic)"}
          })
def crear_consulta(consulta: ConsultaCreate):
    """
    Crea una nueva consulta médica.

    **Validaciones aplicadas:**
    - `paciente_nombre`: Solo letras, espacios y tildes (2-100 chars)
    - `paciente_dni`: Único en BD — si ya existe → **409 Conflict**
    - `medico_nombre`: Debe iniciar con "Dr." o "Dra." + nombre
    - `fecha_consulta`: Rango ±1 año desde hoy
    - `motivo_consulta`: Mínimo 10 caracteres
    - `estado`: Solo pendiente | en_curso | completada | cancelada
    - `costo`: ≥ 0 y ≤ 99,999,999.99
    - `diagnostico`: Opcional (puede ser null)

    **Respuestas:**
    - **201 Created**: Consulta creada con ID asignado
    - **409 Conflict**: El paciente_dni ya existe en la BD
    - **422 Unprocessable Entity**: Datos no pasan las validaciones
    """
    try:
        nuevo_id = insert_consulta(
            paciente_nombre=consulta.paciente_nombre,
            paciente_dni=consulta.paciente_dni,
            medico_nombre=consulta.medico_nombre,
            fecha_consulta=consulta.fecha_consulta,
            motivo_consulta=consulta.motivo_consulta,
            diagnostico=consulta.diagnostico,
            estado=consulta.estado,
            costo=consulta.costo
        )
    except mysql.connector.IntegrityError:
        raise HTTPException(
            status_code=409,
            detail=f"Ya existe una consulta con el DNI '{consulta.paciente_dni}' (Conflict)"
        )

    if not nuevo_id or nuevo_id == 0:
        raise HTTPException(
            status_code=500,
            detail="Error al insertar la consulta en la base de datos"
        )

    row = fetch_consulta_by_id(nuevo_id)

    if not row:
        raise HTTPException(
            status_code=500,
            detail="Error al recuperar la consulta recién creada"
        )

    consultas_db = map_rows_to_consultas([row])
    return consultas_db[0]


@app.put("/consultas/{consulta_id}", response_model=Consulta,
         summary="Actualizar consulta existente",
         tags=["Consultas"],
         responses={
             200: {"description": "Consulta actualizada exitosamente"},
             404: {"description": "Consulta no encontrada"},
             409: {"description": "DNI duplicado con otro registro"},
             422: {"description": "Error de validación en los datos de entrada"}
         })
def actualizar_consulta(consulta_id: int, consulta: ConsultaUpdate):
    """
    Actualiza todos los campos de una consulta existente.

    Aplica las mismas validaciones que POST. Retorna:
    - **200 OK**: Consulta actualizada
    - **404 Not Found**: No existe consulta con ese ID
    - **409 Conflict**: El nuevo paciente_dni ya pertenece a otro registro
    - **422 Unprocessable Entity**: Datos no pasan las validaciones
    """
    row_existente = fetch_consulta_by_id(consulta_id)

    if not row_existente:
        raise HTTPException(
            status_code=404,
            detail=f"Consulta con ID {consulta_id} no encontrada"
        )

    try:
        actualizado = update_consulta(
            consulta_id=consulta_id,
            paciente_nombre=consulta.paciente_nombre,
            paciente_dni=consulta.paciente_dni,
            medico_nombre=consulta.medico_nombre,
            fecha_consulta=consulta.fecha_consulta,
            motivo_consulta=consulta.motivo_consulta,
            diagnostico=consulta.diagnostico,
            estado=consulta.estado,
            costo=consulta.costo
        )
    except mysql.connector.IntegrityError:
        raise HTTPException(
            status_code=409,
            detail=f"Ya existe otra consulta con el DNI '{consulta.paciente_dni}' (Conflict)"
        )

    if not actualizado:
        raise HTTPException(
            status_code=500,
            detail="Error al actualizar la consulta en la base de datos"
        )

    row_actualizado = fetch_consulta_by_id(consulta_id)

    if not row_actualizado:
        raise HTTPException(
            status_code=500,
            detail="Error al recuperar la consulta actualizada"
        )

    consultas_db = map_rows_to_consultas([row_actualizado])
    return consultas_db[0]


@app.delete("/consultas/{consulta_id}", status_code=200,
            summary="Eliminar consulta por ID",
            tags=["Consultas"],
            responses={
                200: {"description": "Consulta eliminada exitosamente", "content": {"application/json": {"example": {"mensaje": "Consulta eliminada exitosamente", "id": 1}}}},
                404: {"description": "Consulta no encontrada"}
            })
def eliminar_consulta(consulta_id: int):
    """
    Elimina una consulta de la base de datos.

    - **200 OK**: Consulta eliminada
    - **404 Not Found**: No existe consulta con ese ID
    """
    row_existente = fetch_consulta_by_id(consulta_id)

    if not row_existente:
        raise HTTPException(
            status_code=404,
            detail=f"Consulta con ID {consulta_id} no encontrada"
        )

    eliminado = delete_consulta(consulta_id)

    if not eliminado:
        raise HTTPException(
            status_code=500,
            detail="Error al eliminar la consulta de la base de datos"
        )

    return {
        "mensaje": "Consulta eliminada exitosamente",
        "id": consulta_id
    }
