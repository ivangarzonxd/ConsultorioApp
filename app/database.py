from dotenv import load_dotenv, find_dotenv
import os
import mysql.connector
from typing import List, Dict, Any, cast
from datetime import datetime
from mysql.connector.cursor import MySQLCursorDict

# Carga .env desde la raíz
load_dotenv(find_dotenv())


def get_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "ConsultorioApp"),
        port=int(os.getenv("DB_PORT", "3306")),
        charset="utf8mb4"
    )


def fetch_all_consultas() -> List[Dict[str, Any]]:
    """
    Ejecuta SELECT * FROM consultorio y devuelve una lista de dicts.
    """
    conn = None
    try:
        conn = get_connection()

        cur: MySQLCursorDict
        cur = conn.cursor(dictionary=True)  # type: ignore[assignment]

        try:
            cur.execute(
                """
                SELECT
                    id,
                    paciente_nombre,
                    paciente_dni,
                    medico_nombre,
                    fecha_consulta,
                    motivo_consulta,
                    diagnostico,
                    estado,
                    costo,
                    creado_en
                FROM consultorio;
                """
            )

            rows = cast(List[Dict[str, Any]], cur.fetchall())
            return rows

        finally:
            cur.close()

    finally:
        if conn:
            conn.close()


def fetch_consulta_by_id(consulta_id: int) -> Dict[str, Any] | None:
    """
    Obtiene una consulta por su ID.
    Retorna un dict con los datos de la consulta o None si no existe.
    """
    conn = None
    try:
        conn = get_connection()

        cur: MySQLCursorDict
        cur = conn.cursor(dictionary=True)  # type: ignore[assignment]

        try:
            cur.execute(
                """
                SELECT
                    id,
                    paciente_nombre,
                    paciente_dni,
                    medico_nombre,
                    fecha_consulta,
                    motivo_consulta,
                    diagnostico,
                    estado,
                    costo,
                    creado_en
                FROM consultorio
                WHERE id = %s
                """,
                (consulta_id,)
            )
            result = cur.fetchone()
            return dict(result) if result else None
        finally:
            cur.close()
    finally:
        if conn:
            conn.close()


def insert_consulta(
    paciente_nombre: str,
    paciente_dni: str,
    medico_nombre: str,
    fecha_consulta: datetime,
    motivo_consulta: str,
    diagnostico: str | None,
    estado: str,
    costo: float
) -> int:
    """
    Inserta una nueva consulta en la base de datos.
    Retorna el ID de la consulta insertada.
    Lanza IntegrityError si el paciente_dni ya existe (→ 409).
    """
    conn = None
    try:
        conn = get_connection()
        cur = conn.cursor()
        try:
            cur.execute(
                """
                INSERT INTO consultorio
                    (paciente_nombre, paciente_dni, medico_nombre,
                     fecha_consulta, motivo_consulta, diagnostico,
                     estado, costo)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    paciente_nombre,
                    paciente_dni,
                    medico_nombre,
                    fecha_consulta,
                    motivo_consulta,
                    diagnostico,
                    estado,
                    costo
                )
            )
            conn.commit()
            return cur.lastrowid or 0
        finally:
            cur.close()
    finally:
        if conn:
            conn.close()


def update_consulta(
    consulta_id: int,
    paciente_nombre: str,
    paciente_dni: str,
    medico_nombre: str,
    fecha_consulta: datetime,
    motivo_consulta: str,
    diagnostico: str | None,
    estado: str,
    costo: float
) -> bool:
    """
    Actualiza los datos de una consulta existente.
    Retorna True si se actualizó correctamente, False si no se encontró.
    Lanza IntegrityError si el paciente_dni duplica otro registro (→ 409).
    """
    conn = None
    try:
        conn = get_connection()
        cur = conn.cursor()
        try:
            cur.execute(
                """
                UPDATE consultorio
                SET
                    paciente_nombre = %s,
                    paciente_dni    = %s,
                    medico_nombre   = %s,
                    fecha_consulta  = %s,
                    motivo_consulta = %s,
                    diagnostico     = %s,
                    estado          = %s,
                    costo           = %s
                WHERE id = %s
                """,
                (
                    paciente_nombre,
                    paciente_dni,
                    medico_nombre,
                    fecha_consulta,
                    motivo_consulta,
                    diagnostico,
                    estado,
                    costo,
                    consulta_id
                )
            )
            conn.commit()
            return cur.rowcount > 0
        finally:
            cur.close()
    finally:
        if conn:
            conn.close()


def delete_consulta(consulta_id: int) -> bool:
    """
    Elimina una consulta de la base de datos por su ID.
    Retorna True si se eliminó correctamente, False si no se encontró.
    """
    conn = None
    try:
        conn = get_connection()
        cur = conn.cursor()
        try:
            cur.execute(
                "DELETE FROM consultorio WHERE id = %s",
                (consulta_id,)
            )
            conn.commit()
            return cur.rowcount > 0
        finally:
            cur.close()
    finally:
        if conn:
            conn.close()
