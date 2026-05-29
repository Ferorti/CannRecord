-- ============================================================
-- Esquema relacional: Banco de datos de cultivares de cannabis
-- Adaptado para SQLite
-- Diferencias respecto a la versión PostgreSQL:
--   - UUID → TEXT (se genera desde la app con uuid.uuid4())
--   - TIMESTAMPTZ → TEXT (ISO 8601: '2025-01-15T10:30:00')
--   - JSONB → TEXT (se serializa/deserializa como JSON desde la app)
--   - BIGSERIAL → INTEGER PRIMARY KEY AUTOINCREMENT
--   - NUMERIC → REAL
--   - Sin CREATE EXTENSION
--   - CHECK IN (...) existe pero SQLite no lo enforcea por defecto;
--     la validación debe hacerse en la capa de aplicación
-- IMPORTANTE: ejecutar siempre al abrir conexión:
--   PRAGMA foreign_keys = ON;
-- ============================================================


-- ============================================================
-- 0. USUARIOS (definido primero por referencias cruzadas)
-- ============================================================

CREATE TABLE usuario (
    id                  TEXT PRIMARY KEY,
    email               TEXT UNIQUE NOT NULL,
    nombre              TEXT,
    id_proveedor_auth   TEXT,
    creado_en           TEXT NOT NULL DEFAULT (datetime('now'))
);


-- ============================================================
-- 1. CAPA ORGANIZACIONAL
-- ============================================================

CREATE TABLE organizacion (
    id          TEXT PRIMARY KEY,
    nombre      TEXT NOT NULL,
    pais        TEXT,
    region      TEXT,
    plan        TEXT NOT NULL DEFAULT 'demo' CHECK (plan IN ('demo', 'basico', 'profesional', 'enterprise')),
    creado_en   TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE sitio (
    id          TEXT PRIMARY KEY,
    org_id      TEXT NOT NULL REFERENCES organizacion(id) ON DELETE CASCADE,
    nombre      TEXT NOT NULL,
    tipo        TEXT NOT NULL CHECK (tipo IN ('indoor', 'greenhouse', 'outdoor')),
    direccion   TEXT,
    latitud     REAL,
    longitud    REAL,
    notas	TEXT,
    creado_en   TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE zona (
    id              TEXT PRIMARY KEY,
    sitio_id        TEXT NOT NULL REFERENCES sitio(id) ON DELETE CASCADE,
    zona_padre_id   TEXT REFERENCES zona(id) ON DELETE SET NULL,
    nombre          TEXT NOT NULL,
    nivel           TEXT NOT NULL CHECK (nivel IN ('sala', 'sector', 'banco', 'campo', 'bloque', 'parcela')),
    area_m2         REAL,
    notas           TEXT
);


-- ============================================================
-- 2. CAPA BIOLÓGICA
-- ============================================================

CREATE TABLE cultivar (
    id              TEXT PRIMARY KEY,
    org_id          TEXT NOT NULL REFERENCES organizacion(id) ON DELETE CASCADE,
    nombre_canonico TEXT NOT NULL,
    nombre_criador  TEXT,
    url_criador     TEXT,
    notas           TEXT,
    creado_en       TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE alias_cultivar (
    id          TEXT PRIMARY KEY,
    cultivar_id TEXT NOT NULL REFERENCES cultivar(id) ON DELETE CASCADE,
    alias       TEXT NOT NULL,
    fuente      TEXT NOT NULL CHECK (fuente IN ('criador', 'mercado', 'laboratorio', 'regulatorio'))
);

CREATE TABLE quimiotipo_cultivar (
    id          TEXT PRIMARY KEY,
    cultivar_id TEXT NOT NULL REFERENCES cultivar(id) ON DELETE CASCADE,
    quimiotipo  TEXT NOT NULL CHECK (quimiotipo IN ('tipo_i', 'tipo_ii', 'tipo_iii', 'desconocido')),
    thc_pct_min REAL,
    thc_pct_max REAL,
    cbd_pct_min REAL,
    cbd_pct_max REAL,
    notas       TEXT  -- ej: "fenotipo dominante", "expresión bajo estrés"
);

CREATE TABLE fuente_propagacion (
    id                  TEXT PRIMARY KEY,
    cultivar_id         TEXT NOT NULL REFERENCES cultivar(id) ON DELETE CASCADE,
    tipo                TEXT NOT NULL CHECK (tipo IN ('planta_madre', 'lote_semilla', 'lote_esqueje')),
    proveedor           TEXT,
    fecha_adquisicion   TEXT,  -- ISO 8601: 'YYYY-MM-DD'
    codigo_lote         TEXT,
    condiciones_almacen TEXT,
    extra               TEXT,  -- JSON serializado
    -- planta_madre:  {"edad_semanas": int, "testeo_patogenos": bool, "fecha_ultimo_corte": str}
    -- lote_semilla:  {"tasa_germinacion_pct": float, "cantidad_semillas": int, "humedad_pct": float}
    -- lote_esqueje:  {"fecha_corte": str, "dias_enraizamiento": int, "tasa_supervivencia_pct": float}
    notas               TEXT,
    creado_en           TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE planta (
    id                      TEXT PRIMARY KEY,
    fuente_propagacion_id   TEXT NOT NULL REFERENCES fuente_propagacion(id),
    zona_id                 TEXT NOT NULL REFERENCES zona(id),
    codigo_tag              TEXT UNIQUE NOT NULL,
    sexo                    TEXT CHECK (sexo IN ('macho', 'hembra', 'hermafrodita', 'desconocido')),
    fecha_plantacion        TEXT,  -- 'YYYY-MM-DD'
    estado                  TEXT NOT NULL CHECK (estado IN ('activa', 'descartada', 'cosechada', 'cuarentena')),
    etapa_fenologica        TEXT CHECK (etapa_fenologica IN ('plantula', 'vegetativo', 'pre_floracion', 'floracion', 'maduracion', 'cosechada')),
    motivo_descarte         TEXT,
    notas                   TEXT,
    creado_en               TEXT NOT NULL DEFAULT (datetime('now'))
);


-- ============================================================
-- 3. CAPA OPERACIONAL
-- ============================================================

CREATE TABLE ciclo_cultivo (
    id              TEXT PRIMARY KEY,
    sitio_id        TEXT NOT NULL REFERENCES sitio(id),
    cultivar_id     TEXT NOT NULL REFERENCES cultivar(id),
    nombre          TEXT NOT NULL,
    fecha_inicio    TEXT,  -- 'YYYY-MM-DD'
    fecha_fin       TEXT,
    estado          TEXT NOT NULL CHECK (estado IN ('planificado', 'activo', 'completado', 'abortado')),
    notas           TEXT,
    creado_en       TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE lote_cultivo (
    id                          TEXT PRIMARY KEY,
    ciclo_cultivo_id            TEXT NOT NULL REFERENCES ciclo_cultivo(id) ON DELETE CASCADE,
    nombre                      TEXT NOT NULL,
    fecha_cosecha_planificada   TEXT,
    fecha_cosecha_real          TEXT,
    cantidad_plantas            INTEGER,
    notas                       TEXT,
    creado_en                   TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE lote_cultivo_planta (
    lote_cultivo_id TEXT NOT NULL REFERENCES lote_cultivo(id) ON DELETE CASCADE,
    planta_id       TEXT NOT NULL REFERENCES planta(id) ON DELETE CASCADE,
    fecha_ingreso   TEXT NOT NULL,
    fecha_egreso    TEXT,
    motivo_egreso   TEXT,
    PRIMARY KEY (lote_cultivo_id, planta_id)
);

CREATE TABLE lote_cosecha (
    id                  TEXT PRIMARY KEY,
    lote_cultivo_id     TEXT NOT NULL REFERENCES lote_cultivo(id),
    fecha_cosecha       TEXT NOT NULL,
    peso_fresco_kg      REAL,
    peso_seco_kg        REAL,
    humedad_pct         REAL,
    peso_trim_kg        REAL,
    metodo_cosecha      TEXT CHECK (metodo_cosecha IN ('manual', 'mecanico')),
    usuario_operador_id TEXT REFERENCES usuario(id),
    notas               TEXT,
    creado_en           TEXT NOT NULL DEFAULT (datetime('now'))
);


-- ============================================================
-- 4. CAPA ANALÍTICA
-- ============================================================

CREATE TABLE muestra (
    id                      TEXT PRIMARY KEY,
    planta_id               TEXT REFERENCES planta(id),
    lote_cosecha_id         TEXT REFERENCES lote_cosecha(id),
    tipo_tejido             TEXT NOT NULL CHECK (tipo_tejido IN ('flor', 'hoja', 'raiz', 'tallo', 'tricoma', 'seco_granel', 'extracto')),
    fecha_recoleccion       TEXT NOT NULL,
    usuario_recolector_id   TEXT REFERENCES usuario(id),
    codigo_laboratorio      TEXT,
    cadena_custodia         TEXT,  -- JSON serializado: [{"transferido_a": str, "fecha": str, "metodo": str}]
    estado                  TEXT NOT NULL CHECK (estado IN ('pendiente', 'enviada', 'recibida', 'analizada', 'rechazada')),
    notas                   TEXT,
    creado_en               TEXT NOT NULL DEFAULT (datetime('now')),
    -- SQLite soporta CHECK con IS NOT NULL pero no enforcea; validar en la app
    CHECK (planta_id IS NOT NULL OR lote_cosecha_id IS NOT NULL)
);

CREATE TABLE resultado_laboratorio (
    id                  TEXT PRIMARY KEY,
    muestra_id          TEXT NOT NULL REFERENCES muestra(id),
    nombre_laboratorio  TEXT NOT NULL,
    metodo              TEXT,
    fecha_analisis      TEXT,
    url_informe         TEXT,
    hash_informe        TEXT,
    estado              TEXT NOT NULL CHECK (estado IN ('borrador', 'validado', 'rechazado')),
    creado_en           TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE item_resultado_laboratorio (
    id                  TEXT PRIMARY KEY,
    resultado_lab_id    TEXT NOT NULL REFERENCES resultado_laboratorio(id) ON DELETE CASCADE,
    nombre_analito      TEXT NOT NULL,
    categoria_analito   TEXT NOT NULL CHECK (categoria_analito IN ('canabinoide', 'terpeno', 'contaminante', 'metal_pesado', 'pesticida', 'microbiologico')),
    valor               REAL NOT NULL,
    unidad              TEXT NOT NULL,
    lod                 REAL,
    loq                 REAL,
    sobre_loq           INTEGER,  -- 0 = false, 1 = true (SQLite no tiene BOOLEAN)
    flag_qc             TEXT CHECK (flag_qc IN ('ok', 'repetir', 'sospechoso', 'fallido'))
);


-- ============================================================
-- 5. CAPA AMBIENTAL
-- ============================================================

CREATE TABLE dispositivo_sensor (
    id                          TEXT PRIMARY KEY,
    sitio_id                    TEXT NOT NULL REFERENCES sitio(id),
    zona_id                     TEXT REFERENCES zona(id),
    tipo                        TEXT NOT NULL CHECK (tipo IN ('temp_hr', 'co2', 'par', 'ec_ph', 'caudal', 'humedad_suelo')),
    modelo                      TEXT,
    numero_serie                TEXT,
    fecha_calibracion           TEXT,
    intervalo_muestreo_segundos INTEGER,
    activo                      INTEGER NOT NULL DEFAULT 1  -- 0/1
);

CREATE TABLE lectura_ambiental (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    dispositivo_id  TEXT NOT NULL REFERENCES dispositivo_sensor(id),
    zona_id         TEXT NOT NULL REFERENCES zona(id),
    timestamp       TEXT NOT NULL,  -- ISO 8601: 'YYYY-MM-DDTHH:MM:SS'
    metrica         TEXT NOT NULL CHECK (metrica IN ('temperatura_c', 'hr_pct', 'vpd_kpa', 'co2_ppm', 'par_umol', 'ec_ms', 'ph', 'humedad_suelo_pct')),
    valor           REAL NOT NULL,
    unidad          TEXT,
    flag_qc         TEXT CHECK (flag_qc IN ('ok', 'sospechoso', 'faltante', 'interpolado'))
);

CREATE INDEX idx_lectura_zona_metrica_ts ON lectura_ambiental (zona_id, metrica, timestamp);


-- ============================================================
-- 6. CAPA DE EVENTOS / TRATAMIENTOS
-- ============================================================

CREATE TABLE evento_tratamiento (
    id                      TEXT PRIMARY KEY,
    lote_cultivo_id         TEXT REFERENCES lote_cultivo(id),
    zona_id                 TEXT REFERENCES zona(id),
    tipo_evento             TEXT NOT NULL CHECK (tipo_evento IN ('riego', 'nutricion', 'ipm', 'cambio_luz', 'poda', 'conduccion', 'estres', 'trasplante', 'otro')),
    timestamp               TEXT NOT NULL,
    duracion_minutos        INTEGER,
    usuario_aplicador_id    TEXT REFERENCES usuario(id),
    parametros              TEXT,  -- JSON serializado
    -- riego:     {"volumen_l": float, "ec_target": float, "ph_target": float}
    -- nutricion: {"producto": str, "dosis_ml_l": float, "ec_target": float, "ph_target": float}
    -- ipm:       {"producto": str, "principio_activo": str, "dosis": str, "plaga_objetivo": str}
    notas                   TEXT
);


-- ============================================================
-- 7. CAPA GENÓMICA (simplificada)
-- ============================================================

CREATE TABLE panel_marcadores (
    id                  TEXT PRIMARY KEY,
    nombre              TEXT NOT NULL,
    version             TEXT,
    cantidad_marcadores INTEGER,
    tecnologia          TEXT CHECK (tecnologia IN ('ssr', 'snp_array', 'gbs', 'seq_dirigida', 'wgs')),
    descripcion         TEXT,
    creado_en           TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE perfil_marcadores (
    id              TEXT PRIMARY KEY,
    muestra_id      TEXT NOT NULL REFERENCES muestra(id),
    panel_id        TEXT NOT NULL REFERENCES panel_marcadores(id),
    fecha_generacion TEXT,
    es_referencia   INTEGER NOT NULL DEFAULT 0,  -- 0/1
    datos_perfil    TEXT NOT NULL,  -- JSON serializado: {"id_marcador": "alelo_string", ...}
    notas           TEXT,
    creado_en       TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE comparacion_identidad (
    id                      TEXT PRIMARY KEY,
    perfil_consulta_id      TEXT NOT NULL REFERENCES perfil_marcadores(id),
    perfil_referencia_id    TEXT NOT NULL REFERENCES perfil_marcadores(id),
    puntaje_similitud       REAL CHECK (puntaje_similitud BETWEEN 0 AND 1),
    coincidencia            INTEGER,  -- 0/1
    metodo                  TEXT,
    fecha_ejecucion         TEXT,
    notas                   TEXT
);


-- ============================================================
-- 8. MEMBRESÍA / ROLES
-- ============================================================

CREATE TABLE membresia_organizacion (
    usuario_id  TEXT NOT NULL REFERENCES usuario(id) ON DELETE CASCADE,
    org_id      TEXT NOT NULL REFERENCES organizacion(id) ON DELETE CASCADE,
    rol         TEXT NOT NULL CHECK (rol IN ('admin', 'tecnico', 'operador_campo')),
    activo      INTEGER NOT NULL DEFAULT 1,  -- 0/1
    ingreso_en  TEXT NOT NULL DEFAULT (datetime('now')),
    PRIMARY KEY (usuario_id, org_id)
);
