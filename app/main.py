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
    description="API REST desacoplada para gestión de consultas médicas"
)


# ========================
# Modelos Pydantic
# ========================

class ConsultaBase(BaseModel):
    """Modelo base con validaciones estrictas para entrada de datos."""

    paciente_nombre: Annotated[str, Field(min_length=2, max_length=100)]
    paciente_dni: Annotated[str, Field(min_length=5, max_length=20)]
    medico_nombre: Annotated[str, Field(min_length=4, max_length=100)]
    fecha_consulta: datetime
    motivo_consulta: Annotated[str, Field(min_length=10, max_length=255)]
    diagnostico: Optional[Annotated[str, Field(max_length=1000)]] = None
    estado: Literal['pendiente', 'en_curso', 'completada', 'cancelada'] = 'pendiente'
    costo: float = Field(ge=0, le=99999999.99)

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

@app.get("/ping")
def ping():
    """Endpoint de prueba."""
    return {"message": "pong"}


@app.get("/consultas", response_model=List[Consulta])
def listar_consultas():
    """
    Devuelve la lista de todas las consultas desde la base de datos.

    - Obtiene datos raw de MySQL
    - Mapea a ConsultaDB (convierte tipos incompatibles)
    - Retorna lista de Consultas
    """
    rows = fetch_all_consultas()
    consultas_db = map_rows_to_consultas(rows)
    return consultas_db


@app.get("/consultas/{consulta_id}", response_model=Consulta)
def obtener_consulta(consulta_id: int):
    """
    Devuelve una consulta específica por su ID.
    Retorna 404 si no existe.
    """
    row = fetch_consulta_by_id(consulta_id)

    if not row:
        raise HTTPException(
            status_code=404,
            detail=f"Consulta con ID {consulta_id} no encontrada"
        )

    consultas_db = map_rows_to_consultas([row])
    return consultas_db[0]


@app.post("/consultas", response_model=Consulta, status_code=201)
def crear_consulta(consulta: ConsultaCreate):
    """
    Crea una nueva consulta en la base de datos.

    - Valida datos con Pydantic (ConsultaCreate)
    - Inserta en MySQL
    - Fuerza 409 Conflict si el paciente_dni ya existe (UNIQUE)
    - Retorna la consulta creada con ID asignado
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


@app.put("/consultas/{consulta_id}", response_model=Consulta)
def actualizar_consulta(consulta_id: int, consulta: ConsultaUpdate):
    """
    Actualiza una consulta existente en la base de datos.

    - Valida que la consulta existe (404 si no)
    - Valida datos con Pydantic (ConsultaUpdate)
    - Fuerza 409 Conflict si el paciente_dni duplica otro registro
    - Actualiza en MySQL
    - Retorna la consulta actualizada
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


@app.delete("/consultas/{consulta_id}", status_code=200)
def eliminar_consulta(consulta_id: int):
    """
    Elimina una consulta existente de la base de datos.

    - Valida que la consulta existe (404 si no)
    - Elimina de MySQL
    - Retorna mensaje de éxito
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
