-- ============================================================
-- Schema adicional: fenotipos y trazabilidad regulatoria
-- Se agrega al schema existente — no modifica tablas previas
-- ============================================================

-- ──────────────────────────────────────────────────────────────
-- FENOTIPOS
-- Formato tidy: una fila por rasgo por planta por fecha.
-- Mismo patrón que lectura_ambiental.
-- ──────────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS observacion_fenotipica (
    id                  TEXT PRIMARY KEY,
    planta_id           TEXT NOT NULL REFERENCES planta(id),
    lote_cultivo_id     TEXT REFERENCES lote_cultivo(id),
    fecha_observacion   TEXT NOT NULL,           -- 'YYYY-MM-DD'
    etapa_fenologica    TEXT CHECK (etapa_fenologica IN (
                            'plantula', 'vegetativo', 'pre_floracion',
                            'floracion', 'maduracion', 'cosecha'
                        )),
    categoria           TEXT NOT NULL CHECK (categoria IN (
                            'morfologica', 'fenologica', 'productiva', 'sanitaria'
                        )),
    rasgo               TEXT NOT NULL,           -- nombre del rasgo observado
    valor_numerico      REAL,                    -- para rasgos cuantitativos
    valor_categorico    TEXT,                    -- para rasgos cualitativos
    unidad              TEXT,                    -- cm, mm, gr, días, etc.
    observador_id       TEXT REFERENCES usuario(id),
    notas               TEXT,
    -- al menos uno de valor_numerico o valor_categorico debe estar presente
    CHECK (valor_numerico IS NOT NULL OR valor_categorico IS NOT NULL)
);

CREATE INDEX IF NOT EXISTS idx_fenotipo_planta_rasgo
    ON observacion_fenotipica (planta_id, rasgo, fecha_observacion);

CREATE INDEX IF NOT EXISTS idx_fenotipo_lote
    ON observacion_fenotipica (lote_cultivo_id, categoria);


-- ──────────────────────────────────────────────────────────────
-- TRAZABILIDAD REGULATORIA
-- Hitos del ciclo regulatorio por ciclo de cultivo o lote.
-- ──────────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS hito_regulatorio (
    id                  TEXT PRIMARY KEY,
    ciclo_cultivo_id    TEXT REFERENCES ciclo_cultivo(id),
    lote_cultivo_id     TEXT REFERENCES lote_cultivo(id),
    tipo_hito           TEXT NOT NULL CHECK (tipo_hito IN (
                            -- Tipos operativos originales
                            'registro_variedad',
                            'autorizacion_cultivo',
                            'inspeccion_establecimiento',
                            'muestreo_oficial',
                            'resultado_analitico_thc',
                            'autorizacion_cosecha',
                            'disposicion_producto',
                            'otro',
                            -- Tipos institucionales (Registro Institucional)
                            'Convenio',
                            'Financiamiento',
                            'Solicitud',
                            'Autorización',
                            'Registro',
                            'Informe',
                            'Operativo',
                            'Logística',
                            'Laboratorio'
                        )),
    fecha_hito          TEXT NOT NULL,           -- 'YYYY-MM-DD'
    organismo           TEXT,                    -- 'SENASA', 'INASE', 'ANMAT', etc.
    numero_expediente   TEXT,
    resultado           TEXT CHECK (resultado IN (
                            'aprobado', 'rechazado', 'pendiente', 'observado'
                        )),
    descripcion         TEXT,
    documento_url       TEXT,                    -- link a documento si existe
    creado_en           TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_hito_ciclo
    ON hito_regulatorio (ciclo_cultivo_id, fecha_hito);
