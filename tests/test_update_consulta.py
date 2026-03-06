import sys
from pathlib import Path
from datetime import datetime

# Agregar la raíz del proyecto al path para los imports
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from app.database import update_consulta

if __name__ == "__main__":
    try:
        resultado = update_consulta(
            consulta_id=1,
            paciente_nombre='Juan Pérez García',
            paciente_dni='12345678A',
            medico_nombre='Dr. Carlos Mendoza',
            fecha_consulta=datetime(2026, 3, 10, 9, 0, 0),
            motivo_consulta='Dolor de cabeza persistente — seguimiento programado',
            diagnostico='Migraña tensional — tratamiento con ibuprofeno',
            estado='completada',
            costo=50.00
        )

        if resultado:
            print('✅ Consulta actualizada correctamente')
        else:
            print('⚠️ Consulta no encontrada')
    except Exception as e:
        print('❌ Error al actualizar consulta →', e)

# ===== EJECUCIÓN DESDE CMD =====
# python tests/test_update_consulta.py
