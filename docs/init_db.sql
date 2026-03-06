-- =====================================================
-- Base de datos: ConsultorioApp
-- Tabla: consultorio
-- =====================================================

-- 1) Crear base de datos
DROP DATABASE IF EXISTS ConsultorioApp;
CREATE DATABASE IF NOT EXISTS ConsultorioApp
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

-- 2) Usar la base de datos
USE ConsultorioApp;

-- 3) Crear tabla consultorio
CREATE TABLE consultorio (
  id INT UNSIGNED AUTO_INCREMENT,                                    -- PK, campo automático
  paciente_nombre VARCHAR(100) NOT NULL,                             -- Validación de texto
  paciente_dni VARCHAR(20) NOT NULL,                                 -- UNIQUE → forzar 409 Conflict
  medico_nombre VARCHAR(100) NOT NULL,                               -- Validación regex (Dr./Dra.)
  fecha_consulta DATETIME NOT NULL,                                  -- Validación lógica (rango)
  motivo_consulta VARCHAR(255) NOT NULL,                             -- Longitud mínima (10 chars)
  diagnostico TEXT NULL,                                             -- Campo opcional
  estado ENUM('pendiente','en_curso','completada','cancelada')
         NOT NULL DEFAULT 'pendiente',                               -- Validación controlada
  costo DECIMAL(10,2) NOT NULL,                                      -- Validación numérica (>= 0)
  creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP,                     -- Campo automático

  CONSTRAINT pk_consultorio PRIMARY KEY (id),
  CONSTRAINT uq_consultorio_dni UNIQUE (paciente_dni)
);

-- =====================================================
-- 4) Datos de ejemplo (seed data)
-- =====================================================

INSERT INTO consultorio
  (paciente_nombre, paciente_dni, medico_nombre, fecha_consulta, motivo_consulta, diagnostico, estado, costo)
VALUES
  ('Juan Pérez García',      '12345678A', 'Dr. Carlos Mendoza',  '2026-03-10 09:00:00', 'Dolor de cabeza persistente desde hace una semana',       'Migraña tensional',                   'completada', 45.00),
  ('María López Fernández',  '23456789B', 'Dra. Ana Martínez',   '2026-03-12 10:30:00', 'Revisión general anual de rutina preventiva',             NULL,                                  'pendiente',  60.00),
  ('Carlos Rodríguez Díaz',  '34567890C', 'Dr. Roberto Sánchez', '2026-03-08 14:00:00', 'Dolor en la rodilla izquierda al caminar',                'Tendinitis rotuliana leve',           'completada', 55.00),
  ('Ana Torres Vega',        '45678901D', 'Dra. Laura Jiménez',  '2026-03-15 11:00:00', 'Control de presión arterial mensual programado',          NULL,                                  'pendiente',  35.00),
  ('Pedro Ramírez Luna',     '56789012E', 'Dr. Carlos Mendoza',  '2026-03-09 08:30:00', 'Fiebre alta y dolor de garganta muy intenso',             'Faringitis aguda bacteriana',         'completada', 40.00),
  ('Lucía Herrera Castro',   '67890123F', 'Dra. Ana Martínez',   '2026-03-20 16:00:00', 'Alergia estacional con congestión nasal severa',          NULL,                                  'pendiente',  50.00),
  ('Diego Morales Ríos',     '78901234G', 'Dr. Roberto Sánchez', '2026-03-07 09:30:00', 'Dolor abdominal agudo en zona inferior derecha',          'Gastritis aguda por estrés',          'completada', 65.00),
  ('Sofía Vargas Pinto',     '89012345H', 'Dra. Laura Jiménez',  '2026-03-18 13:00:00', 'Consulta dermatológica por erupción cutánea extensa',     NULL,                                  'en_curso',   70.00),
  ('Roberto Campos Silva',   '90123456I', 'Dr. Carlos Mendoza',  '2026-03-25 10:00:00', 'Seguimiento post-operatorio de cirugía menor programado', NULL,                                  'pendiente',  45.00),
  ('Elena Navarro Ruiz',     '01234567J', 'Dra. Ana Martínez',   '2026-03-06 15:30:00', 'Insomnio crónico y ansiedad desde hace dos meses',        'Trastorno de ansiedad generalizada',  'cancelada',  80.00);

-- =====================================================
-- Usuario de base de datos para la aplicación
-- =====================================================

-- Crear usuario (si no existe)
CREATE USER IF NOT EXISTS 'consultorio_user'@'localhost'
IDENTIFIED BY 'consultorio123';

-- Otorgar todos los permisos SOLO sobre la base ConsultorioApp
GRANT ALL PRIVILEGES ON ConsultorioApp.* TO 'consultorio_user'@'localhost';

-- Aplicar cambios de privilegios
FLUSH PRIVILEGES;

-- SELECT * FROM consultorio;
