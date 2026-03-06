import sys
from pathlib import Path
from datetime import datetime

# Agregar la raíz del proyecto al path para los imports
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from app.database import insert_consulta

if __name__ == "__main__":
    try:
        nuevo_id = insert_consulta(
            paciente_nombre='Laura Gómez Pérez',
            paciente_dni='99887766X',
            medico_nombre='Dr. Carlos Mendoza',
            fecha_consulta=datetime(2026, 4, 15, 10, 0, 0),
            motivo_consulta='Dolor lumbar persistente desde hace dos semanas',
            diagnostico=None,
            estado='pendiente',
            costo=55.00
        )

        print('🆔 ID consulta insertada →', nuevo_id)
    except Exception as e:
        print('❌ Error al insertar consulta →', e)

# ===== EJECUCIÓN DESDE CMD =====
# python tests/test_insert_consulta.py
