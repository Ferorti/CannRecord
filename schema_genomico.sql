-- ============================================================
-- Schema adicional: módulo genómico
-- Se agrega al schema existente — no modifica tablas previas
-- Todas las tablas referencian muestra como punto de entrada
-- ============================================================

CREATE TABLE IF NOT EXISTS analisis_genomico (
    id                      TEXT PRIMARY KEY,
    muestra_id              TEXT NOT NULL REFERENCES muestra(id),
    genoma_referencia       TEXT NOT NULL,   -- ej: "Jamaican Lion Mother GCA_012923435.1"
    secuenciador            TEXT,            -- ej: "Illumina MiSeq"
    tipo_analisis           TEXT NOT NULL CHECK (tipo_analisis IN ('wgs', 'gbs', 'snp_array', 'seq_dirigida')),
    fecha_analisis          TEXT,
    bases_secuenciadas      INTEGER,         -- sin separador de miles: 47585522
    cobertura_promedio      REAL,            -- punto decimal: 20.2
    cobertura_mediana       REAL,            -- 22.03
    genes_analizados        INTEGER,         -- 26927
    genes_sin_cobertura     INTEGER,         -- 143
    genes_cobertura_baja    INTEGER,         -- cobertura < 1x: 333
    contenido_gc_pct        REAL,            -- 38.0
    notas                   TEXT,
    creado_en               TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS resultado_sexo (
    id                  TEXT PRIMARY KEY,
    analisis_id         TEXT NOT NULL REFERENCES analisis_genomico(id) ON DELETE CASCADE,
    y_ratio             REAL NOT NULL,       -- 0.022
    sexo_inferido       TEXT NOT NULL CHECK (sexo_inferido IN ('femenino', 'masculino', 'indeterminado')),
    notas               TEXT
);

CREATE TABLE IF NOT EXISTS resultado_quimiotipo_genomico (
    id                  TEXT PRIMARY KEY,
    analisis_id         TEXT NOT NULL REFERENCES analisis_genomico(id) ON DELETE CASCADE,
    quimiotipo_inferido TEXT NOT NULL CHECK (quimiotipo_inferido IN ('tipo_i', 'tipo_ii', 'tipo_iii', 'tipo_iv', 'indeterminado')),
    metodo              TEXT,                -- ej: "cobertura_alelos_sintetasa"
    notas               TEXT                 -- descripción de genes presentes/ausentes
);

CREATE TABLE IF NOT EXISTS resultado_diversidad (
    id                          TEXT PRIMARY KEY,
    analisis_id                 TEXT NOT NULL REFERENCES analisis_genomico(id) ON DELETE CASCADE,
    heterocigosidad_pct         REAL,        -- 17.8
    total_variantes             INTEGER,     -- 9908382
    variantes_codificantes      INTEGER,     -- 324703
    variantes_regulatorias      INTEGER,
    variantes_intergenicas      INTEGER,
    variantes_unicas_pct        REAL,        -- 6.3
    variantes_sinonimas_pct     REAL,        -- 45.2
    variantes_missense_pct      REAL,        -- 42.0
    notas                       TEXT
);

CREATE TABLE IF NOT EXISTS cobertura_gen (
    id                  TEXT PRIMARY KEY,
    analisis_id         TEXT NOT NULL REFERENCES analisis_genomico(id) ON DELETE CASCADE,
    nombre_gen          TEXT NOT NULL,       -- 'CBDAS', 'THCAS', 'TPS1', etc.
    gen_id              TEXT,                -- ID en genoma referencia
    contig              TEXT,
    posicion_inicio     INTEGER,
    posicion_fin        INTEGER,
    strand              TEXT CHECK (strand IN ('+', '-')),
    cobertura_promedio  REAL,
    presente            INTEGER NOT NULL DEFAULT 1  -- 0/1
);

CREATE TABLE IF NOT EXISTS variante_gen_interes (
    id                  TEXT PRIMARY KEY,
    analisis_id         TEXT NOT NULL REFERENCES analisis_genomico(id) ON DELETE CASCADE,
    nombre_gen          TEXT NOT NULL,       -- 'PKSA-3b'
    gen_id              TEXT,                -- 'EFW9900007670'
    contig              TEXT,
    posicion            INTEGER,
    cambio_nucleotido   TEXT,                -- 'c.298G>A'
    cambio_proteina     TEXT,                -- 'p.Ala100Thr'
    tipo_variante       TEXT CHECK (tipo_variante IN (
                            'missense', 'sinonima', 'frameshift',
                            'inframe_insertion', 'inframe_deletion',
                            'splicing', 'stop_gained', 'otro'
                        )),
    impacto             TEXT CHECK (impacto IN ('alto', 'moderado', 'bajo', 'modificador'))
);

CREATE TABLE IF NOT EXISTS resultado_similitud_genomica (
    id                  TEXT PRIMARY KEY,
    analisis_id         TEXT NOT NULL REFERENCES analisis_genomico(id) ON DELETE CASCADE,
    variedad_referencia TEXT NOT NULL,       -- 'BigE'
    metodo              TEXT,                -- 'PCA + dendrograma'
    nivel_similitud     TEXT CHECK (nivel_similitud IN ('alta', 'moderada', 'baja')),
    notas               TEXT
);

-- Índices útiles para queries frecuentes
CREATE INDEX IF NOT EXISTS idx_cobertura_gen_analisis ON cobertura_gen (analisis_id, nombre_gen);
CREATE INDEX IF NOT EXISTS idx_variante_analisis ON variante_gen_interes (analisis_id, nombre_gen);
