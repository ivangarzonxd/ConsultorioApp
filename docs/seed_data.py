"""
Script para reinicializar los datos de la tabla consultorio con encoding UTF-8 correcto.
Ejecutar desde la raíz del proyecto: python docs/seed_data.py
"""
import sys
from pathlib import Path

# Agregar la raíz del proyecto al path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from app.database import get_connection


def seed_data():
    conn = None
    try:
        conn = get_connection()
        cur = conn.cursor()

        # Limpiar tabla y reiniciar auto_increment
        cur.execute("DELETE FROM consultorio")
        cur.execute("ALTER TABLE consultorio AUTO_INCREMENT = 1")

        registros = [
            ('Juan Pérez García',      '12345678A', 'Dr. Carlos Mendoza',  '2026-03-10 09:00:00', 'Dolor de cabeza persistente desde hace una semana',       'Migraña tensional',                  'completada', 45.00),
            ('María López Fernández',  '23456789B', 'Dra. Ana Martínez',   '2026-03-12 10:30:00', 'Revisión general anual de rutina preventiva',             None,                                 'pendiente',  60.00),
            ('Carlos Rodríguez Díaz',  '34567890C', 'Dr. Roberto Sánchez', '2026-03-08 14:00:00', 'Dolor en la rodilla izquierda al caminar',                'Tendinitis rotuliana leve',          'completada', 55.00),
            ('Ana Torres Vega',        '45678901D', 'Dra. Laura Jiménez',  '2026-03-15 11:00:00', 'Control de presión arterial mensual programado',          None,                                 'pendiente',  35.00),
            ('Pedro Ramírez Luna',     '56789012E', 'Dr. Carlos Mendoza',  '2026-03-09 08:30:00', 'Fiebre alta y dolor de garganta muy intenso',             'Faringitis aguda bacteriana',        'completada', 40.00),
            ('Lucía Herrera Castro',   '67890123F', 'Dra. Ana Martínez',   '2026-03-20 16:00:00', 'Alergia estacional con congestión nasal severa',          None,                                 'pendiente',  50.00),
            ('Diego Morales Ríos',     '78901234G', 'Dr. Roberto Sánchez', '2026-03-07 09:30:00', 'Dolor abdominal agudo en zona inferior derecha',          'Gastritis aguda por estrés',         'completada', 65.00),
            ('Sofía Vargas Pinto',     '89012345H', 'Dra. Laura Jiménez',  '2026-03-18 13:00:00', 'Consulta dermatológica por erupción cutánea extensa',     None,                                 'en_curso',   70.00),
            ('Roberto Campos Silva',   '90123456I', 'Dr. Carlos Mendoza',  '2026-03-25 10:00:00', 'Seguimiento post-operatorio de cirugía menor programado', None,                                 'pendiente',  45.00),
            ('Elena Navarro Ruiz',     '01234567J', 'Dra. Ana Martínez',   '2026-03-06 15:30:00', 'Insomnio crónico y ansiedad desde hace dos meses',        'Trastorno de ansiedad generalizada', 'cancelada',  80.00),
        ]

        cur.executemany(
            """
            INSERT INTO consultorio
                (paciente_nombre, paciente_dni, medico_nombre,
                 fecha_consulta, motivo_consulta, diagnostico,
                 estado, costo)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """,
            registros
        )

        conn.commit()
        print(f'✅ {cur.rowcount} registros insertados con encoding UTF-8 correcto')

        # Verificar tildes
        cur2 = conn.cursor(dictionary=True)
        cur2.execute("SELECT id, paciente_nombre FROM consultorio ORDER BY id")
        for row in cur2.fetchall():
            print(f"   {row['id']:>2}. {row['paciente_nombre']}")
        cur2.close()
        cur.close()

    except Exception as e:
        print(f'❌ Error: {e}')
    finally:
        if conn:
            conn.close()


if __name__ == "__main__":
    seed_data()
