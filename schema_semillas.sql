-- ============================================================
-- Schema adicional: gestión de semillas
-- Extiende fuente_propagacion sin modificarla
-- Stock calculado = stock_inicial + SUM(movimientos)
-- ============================================================

CREATE TABLE IF NOT EXISTS lote_semilla (
    id                      TEXT PRIMARY KEY,
    cultivar_id             TEXT NOT NULL REFERENCES cultivar(id),
    fuente_propagacion_id   TEXT REFERENCES fuente_propagacion(id),
    -- FK opcional — vincula con el registro existente en fuente_propagacion
    proveedor               TEXT,
    codigo_lote             TEXT NOT NULL,
    fecha_adquisicion       TEXT NOT NULL,       -- 'YYYY-MM-DD'
    stock_inicial           INTEGER NOT NULL,    -- unidades (semillas)
    fecha_vencimiento_est   TEXT,               -- estimada según condiciones
    condiciones_almacen     TEXT,               -- descripción texto
    temperatura_almacen_c   REAL,               -- temperatura objetivo
    humedad_almacen_pct     REAL,               -- HR objetivo
    estado                  TEXT NOT NULL DEFAULT 'activo' CHECK (
                                estado IN ('activo', 'agotado', 'vencido', 'cuarentena')
                            ),
    org_id                  TEXT NOT NULL REFERENCES organizacion(id),
    sitio_id                TEXT REFERENCES sitio(id),
    notas                   TEXT,
    creado_en               TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS movimiento_semilla (
    id                  TEXT PRIMARY KEY,
    lote_semilla_id     TEXT NOT NULL REFERENCES lote_semilla(id),
    fecha               TEXT NOT NULL,           -- 'YYYY-MM-DD'
    tipo                TEXT NOT NULL CHECK (tipo IN (
                            'ingreso',           -- entrada inicial o reposición
                            'siembra',           -- salida para cultivo
                            'descarte',          -- semillas no viables descartadas
                            'transferencia',     -- movimiento entre sitios
                            'ajuste'             -- corrección de inventario
                        )),
    cantidad            INTEGER NOT NULL,
    -- positivo para entradas (ingreso), negativo para salidas (siembra, descarte, etc.)
    lote_cultivo_id     TEXT REFERENCES lote_cultivo(id),
    -- solo para tipo = 'siembra' — vincula con el lote que generó esas plantas
    usuario_id          TEXT REFERENCES usuario(id),
    motivo              TEXT,
    notas               TEXT,
    creado_en           TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS evento_germinacion (
    id                      TEXT PRIMARY KEY,
    movimiento_semilla_id   TEXT NOT NULL REFERENCES movimiento_semilla(id),
    lote_cultivo_id         TEXT NOT NULL REFERENCES lote_cultivo(id),
    fecha_siembra           TEXT NOT NULL,
    fecha_evaluacion        TEXT NOT NULL,       -- cuando se contó resultado
    semillas_sembradas      INTEGER NOT NULL,
    semillas_germinadas     INTEGER NOT NULL,
    semillas_descartadas    INTEGER,
    dias_germinacion        INTEGER,             -- días promedio a germinación
    tasa_germinacion_real   REAL,               -- calculada: germinadas/sembradas
    notas                   TEXT,
    usuario_id              TEXT REFERENCES usuario(id)
);

-- Vista útil para stock actual por lote
-- En SQLite no hay vistas materializadas — esta es una vista simple
CREATE VIEW IF NOT EXISTS stock_semilla AS
SELECT
    ls.id,
    ls.codigo_lote,
    c.nombre_canonico AS variedad,
    o.nombre AS organizacion,
    ls.stock_inicial,
    ls.estado,
    ls.fecha_vencimiento_est,
    COALESCE(SUM(m.cantidad), 0) AS movimientos_total,
    ls.stock_inicial + COALESCE(SUM(m.cantidad), 0) AS stock_actual
FROM lote_semilla ls
JOIN cultivar c ON c.id = ls.cultivar_id
JOIN organizacion o ON o.id = ls.org_id
LEFT JOIN movimiento_semilla m ON m.lote_semilla_id = ls.id
GROUP BY ls.id;

CREATE INDEX IF NOT EXISTS idx_movimiento_lote ON movimiento_semilla (lote_semilla_id, fecha);
CREATE INDEX IF NOT EXISTS idx_movimiento_cultivo ON movimiento_semilla (lote_cultivo_id);
