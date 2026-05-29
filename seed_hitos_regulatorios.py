"""
seed_hitos_regulatorios.py — Hitos institucionales reales de Canndico (2021–2025).

Prerrequisitos: migrar_datos_reales.py, seed_canndico.py, seed_hashes.py ejecutados.

Pasos:
  1. Migra hito_regulatorio con CHECK constraint expandido (tipos institucionales).
  2. Inserta los 28 hitos en orden cronológico con IDs fijos.
  3. Llama a seed_hashes.py para calcular hashes de los nuevos registros.

Uso:
    python seed_hitos_regulatorios.py
"""

import pathlib
import sqlite3
import subprocess
import sys

from migrar_datos_reales import ORG_CANNDICO  # noqa: F401 — confirma que el módulo existe

DB_PATH = pathlib.Path(__file__).resolve().parent / "cannabis_demo.db"

conn = sqlite3.connect(str(DB_PATH))
conn.execute("PRAGMA foreign_keys = ON")
conn.row_factory = sqlite3.Row
cur = conn.cursor()


# ── PASO 1: Migrar tabla con CHECK constraint expandido ───────────────────────

print("Paso 1 — Migrando tabla hito_regulatorio...")

# Guardar datos existentes antes de hacer cambios DDL
existing = [dict(r) for r in cur.execute("SELECT * FROM hito_regulatorio").fetchall()]
print(f"  Guardando {len(existing)} registros existentes...")

# Desactivar FK para poder hacer DROP/CREATE sin violar integridad referencial
conn.execute("PRAGMA foreign_keys = OFF")
conn.commit()

cur.execute("DROP TABLE IF EXISTS hito_regulatorio")

cur.execute("""
CREATE TABLE hito_regulatorio (
    id                  TEXT PRIMARY KEY,
    ciclo_cultivo_id    TEXT REFERENCES ciclo_cultivo(id),
    lote_cultivo_id     TEXT REFERENCES lote_cultivo(id),
    tipo_hito           TEXT NOT NULL CHECK (tipo_hito IN (
                            'registro_variedad',
                            'autorizacion_cultivo',
                            'inspeccion_establecimiento',
                            'muestreo_oficial',
                            'resultado_analitico_thc',
                            'autorizacion_cosecha',
                            'disposicion_producto',
                            'otro',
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
    fecha_hito          TEXT NOT NULL,
    organismo           TEXT,
    numero_expediente   TEXT,
    resultado           TEXT CHECK (resultado IN (
                            'aprobado', 'rechazado', 'pendiente', 'observado'
                        )),
    descripcion         TEXT,
    documento_url       TEXT,
    creado_en           TEXT NOT NULL DEFAULT (datetime('now')),
    hash_contenido      TEXT
)
""")

cur.execute("""
CREATE INDEX IF NOT EXISTS idx_hito_ciclo
    ON hito_regulatorio (ciclo_cultivo_id, fecha_hito)
""")

# Restaurar registros previos
restaurados = 0
for row in existing:
    try:
        cur.execute("""
            INSERT OR IGNORE INTO hito_regulatorio
            (id, ciclo_cultivo_id, lote_cultivo_id, tipo_hito, fecha_hito,
             organismo, numero_expediente, resultado, descripcion,
             documento_url, creado_en, hash_contenido)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?)
        """, (
            row.get("id"), row.get("ciclo_cultivo_id"), row.get("lote_cultivo_id"),
            row.get("tipo_hito"), row.get("fecha_hito"), row.get("organismo"),
            row.get("numero_expediente"), row.get("resultado"), row.get("descripcion"),
            row.get("documento_url"), row.get("creado_en"), row.get("hash_contenido"),
        ))
        restaurados += 1
    except sqlite3.Error as e:
        print(f"  WARN al restaurar {row.get('id')}: {e}")

conn.commit()
conn.execute("PRAGMA foreign_keys = ON")
conn.commit()
print(f"  Migración OK — {restaurados} registros previos restaurados.")


# ── PASO 2: Resolver lote_cultivo_ids ─────────────────────────────────────────

print("\nPaso 2 — Resolviendo lote_cultivo_ids...")

_lc = cur.execute(
    "SELECT id FROM lote_cultivo WHERE id = 'lc-n01-c1qcbd-001'"
).fetchone()
LC_N01_C1 = _lc["id"] if _lc else None

_lc = cur.execute(
    "SELECT id FROM lote_cultivo WHERE id = 'lc-n02-aromito-001'"
).fetchone()
LC_N02_AR = _lc["id"] if _lc else None

if not LC_N01_C1:
    print("  WARN: lc-n01-c1qcbd-001 no encontrado — lote NULL en hitos afectados")
if not LC_N02_AR:
    print("  WARN: lc-n02-aromito-001 no encontrado — lote NULL en hitos afectados")

print(f"  LC_N01_C1 = {LC_N01_C1}")
print(f"  LC_N02_AR = {LC_N02_AR}")


# ── PASO 3: Insertar los 28 hitos institucionales ─────────────────────────────

print("\nPaso 3 — Insertando hitos institucionales...")

HITOS = [
    # (id, fecha, tipo, organismos, expediente, descripción, lote_id)
    (
        "hit-2021-001", "2021-12-01",
        "Convenio", "INTA / Canndico",
        "Res. INTA 1195/2021",
        "Aprobación del convenio de cooperación para I+D en EEA Oliveros.",
        None,
    ),
    (
        "hit-2022-001", "2022-04-01",
        "Financiamiento", "ASACTEI / Canndico",
        "Emprende EBT 2021",
        "Selección del proyecto de plataforma bioinformática para subsidio.",
        None,
    ),
    (
        "hit-2022-002", "2022-05-16",
        "Solicitud", "MINSAL / Canndico",
        "EX-2022-48524099-APN-DD#MS",
        "Solicitud formal de autorización de cultivo.",
        None,
    ),
    (
        "hit-2022-003", "2022-08-03",
        "Autorización", "MINSAL / Canndico",
        "RESOL-2022-1486-APN-MS",
        "Aprobación oficial del Plan de Cultivo Canndico.",
        None,
    ),
    (
        "hit-2022-004", "2022-11-15",
        "Registro", "INASE / Canndico",
        "RNCyFS Nº 11.417",
        "Habilitación como Criadero y Productor (Categorías A, F, H).",
        None,
    ),
    (
        "hit-2023-001", "2023-08-01",
        "Financiamiento", "Fundación Sadosky / Leloir",
        "PAC PyMES / Sadosky",
        "Aprobación de fondos para solución informática de breeding.",
        None,
    ),
    (
        "hit-2023-002", "2023-10-01",
        "Financiamiento", "MinCyT / CONICET / Leloir",
        "RESOL-2023-2898-APN-MCT",
        "Aprobación del proyecto de metabolómica (Proyecto Asociativo 128).",
        None,
    ),
    (
        "hit-2023-003", "2023-10-26",
        "Solicitud", "ARICCAME / Canndico",
        "EX-2023-124649632",
        "Solicitud formal de licencia ante la nueva agencia regulatoria.",
        None,
    ),
    (
        "hit-2024-001", "2024-01-15",
        "Registro", "SENASA / Canndico",
        "RL-2024-04782445",
        "Inscripción en RENFO como operador de material vegetal.",
        None,
    ),
    (
        "hit-2024-002", "2024-01-31",
        "Autorización", "INASE / Canndico",
        "NO-2024-11292414",
        "Permiso para traslado de plantines (clones) desde CEIS.",
        LC_N01_C1,
    ),
    (
        "hit-2024-003", "2024-03-26",
        "Informe", "MINSAL / Canndico",
        "PV-2024-31751933",
        "Presentación y recepción de Informes Trimestrales V y VI.",
        None,
    ),
    (
        "hit-2024-004", "2024-06-25",
        "Informe", "MINSAL / Canndico",
        "PV-2024-66274937",
        "Presentación y recepción de Informe Trimestral VII.",
        None,
    ),
    (
        "hit-2024-005", "2024-08-29",
        "Informe", "MINSAL / Canndico",
        "PV-2024-93071601",
        "Presentación y recepción de Informe Trimestral VIII.",
        None,
    ),
    (
        "hit-2024-006", "2024-10-01",
        "Operativo", "INTA / Canndico",
        None,
        "Inicio de siembra de lote Exterior (Outdoor - 80 plantas).",
        None,
    ),
    (
        "hit-2024-007", "2024-11-28",
        "Convenio", "NISOR / Canndico",
        "Convenio Marco",
        "Acuerdo de cooperación horizontal en toda la cadena de valor.",
        None,
    ),
    (
        "hit-2024-008", "2024-12-13",
        "Logística", "NISOR / Canndico",
        "Acta Complementaria N1",
        "Protocolo para servicio de secado y envasado en Laguna Paiva.",
        None,
    ),
    (
        "hit-2024-009", "2024-12-18",
        "Logística", "Canndico / Le Caburé",
        "Informe Cosecha N1",
        "Cosecha de 505 plantas C1-QCBD (138,87 kg húmedos).",
        LC_N01_C1,
    ),
    (
        "hit-2024-010", "2024-12-19",
        "Logística", "SENASA / ARCA",
        "Remito ARCA",
        "Traslado de material húmedo a instalaciones de NISOR.",
        None,
    ),
    (
        "hit-2025-001", "2025-01-06",
        "Logística", "NISOR / Canndico",
        "Acta Complementaria N2",
        "Cesión de material seco C1-QCBD a cambio de 1.000 semillas Aromito.",
        None,
    ),
    (
        "hit-2025-002", "2025-02-21",
        "Laboratorio", "UNR (FBCB) / Canndico",
        "Perfil Cannabinoides",
        "Resultados químicos de la resina C1-QCBD.",
        None,
    ),
    (
        "hit-2025-003", "2025-02-13",
        "Informe", "MINSAL / Canndico",
        "PV-2025-15862867",
        "Presentación y recepción de Informe Trimestral IX.",
        None,
    ),
    (
        "hit-2025-004", "2025-03-13",
        "Financiamiento", "Santa Fe Govt / CONICET",
        "Proyecto TI0420242230",
        "Aprobación proyecto TecnoIndustria 2024 para extracción.",
        None,
    ),
    (
        "hit-2025-005", "2025-03-01",
        "Operativo", "Canndico / NISOR",
        "Acta Compl. N2",
        "Siembra de 1.000 semillas Aromito (Ciclo 2).",
        LC_N02_AR,
    ),
    (
        "hit-2025-006", "2025-06-09",
        "Convenio", "CONICET / Canndico",
        "CONVE-2025-61976774",
        "Convenio de colaboración para extracción de resinas con INCAPE.",
        None,
    ),
    (
        "hit-2025-007", "2025-06-17",
        "Logística", "Canndico / INCAPE",
        "Remito Interno",
        "Traslado de 18,5 kg de material seco Aromito/C1-QCBD a INCAPE.",
        LC_N02_AR,
    ),
    (
        "hit-2025-008", "2025-10-01",
        "Laboratorio", "UNL (FBCB) / INCAPE",
        "Informes 1137 / 1138",
        "Análisis cuali-cuantitativo de Muestras 1 y 2 (Resina Aromito).",
        None,
    ),
    (
        "hit-2025-009", "2025-10-24",
        "Operativo", "INTA / Canndico",
        "Nota a Dir. EEA",
        "Notificación de interrupción del plan de cultivo.",
        None,
    ),
    (
        "hit-2025-010", "2025-11-28",
        "Informe", "MINSAL / Canndico",
        "Informe XII y XIII",
        "Elevación de informes finales y cierre de actividades.",
        None,
    ),
]

insertados = 0
for (hid, fecha, tipo, organismos, expediente, desc, lote_id) in HITOS:
    cur.execute("""
        INSERT OR REPLACE INTO hito_regulatorio
        (id, ciclo_cultivo_id, lote_cultivo_id, tipo_hito, fecha_hito,
         organismo, numero_expediente, resultado, descripcion)
        VALUES (?, NULL, ?, ?, ?, ?, ?, NULL, ?)
    """, (hid, lote_id, tipo, fecha, organismos, expediente, desc))
    insertados += 1
    print(f"  {hid}  {fecha}  [{tipo}]  {desc[:55]}{'…' if len(desc) > 55 else ''}")

conn.commit()
print(f"\n  {insertados} hitos insertados / actualizados.")


# ── PASO 4: Calcular hashes ───────────────────────────────────────────────────

print("\nPaso 4 — Calculando hashes (seed_hashes.py)...")

script_hashes = pathlib.Path(__file__).resolve().parent / "seed_hashes.py"
resultado = subprocess.run(
    [sys.executable, str(script_hashes), str(DB_PATH)],
    capture_output=True, text=True
)
if resultado.returncode != 0:
    print("  ERROR al ejecutar seed_hashes.py:")
    print(resultado.stderr)
else:
    for linea in resultado.stdout.splitlines():
        print(f"  {linea}")


# ── Resumen final ──────────────────────────────────────────────────────────────

total = cur.execute("SELECT COUNT(*) FROM hito_regulatorio").fetchone()[0]
total_inst = cur.execute("""
    SELECT COUNT(*) FROM hito_regulatorio
    WHERE tipo_hito IN (
        'Convenio','Financiamiento','Solicitud','Autorización',
        'Registro','Informe','Operativo','Logística','Laboratorio'
    )
""").fetchone()[0]

print(f"\nResumen:")
print(f"  hito_regulatorio total:          {total:>4} filas")
print(f"  hito_regulatorio institucional:  {total_inst:>4} filas")

conn.close()
print("\nDone.")
