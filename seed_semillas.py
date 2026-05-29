"""
Script de seed: banco de semillas C1-QCBD de Canndico.
Requiere que ya se hayan corrido migrar_datos_reales.py y seed_canndico.py.

Canndico N-01 usó 550 plantines (esquejes CEIS). Paralelamente se adquirió
un lote de semillas C1-QCBD de CEIS como banco de germoplasma.
En el ciclo N-02 se usaron 30 semillas → 28 plantas C1-QCBD.
Aromito (NISOR SRL) ya está cubierto por seed_canndico.py.

Uso:
    python seed_semillas.py
    python seed_semillas.py /ruta/a/cannabis_demo.db
"""

import sqlite3
import sys

DB_PATH = sys.argv[1] if len(sys.argv) > 1 else "cannabis_demo.db"
SCHEMA_PATH = sys.argv[2] if len(sys.argv) > 2 else "schema_semillas.sql"

conn = sqlite3.connect(DB_PATH)
conn.execute("PRAGMA foreign_keys = ON")
conn.row_factory = sqlite3.Row
cur = conn.cursor()

# ── Aplicar schema ────────────────────────────────────────────────────────────

with open(SCHEMA_PATH) as f:
    conn.executescript(f.read())
print("Schema semillas aplicado.")

# ── Obtener referencias ───────────────────────────────────────────────────────

org_canndico = cur.execute(
    "SELECT id FROM organizacion WHERE nombre = 'Canndico SRL'"
).fetchone()["id"]

sitio_inta = cur.execute(
    "SELECT id FROM sitio WHERE nombre LIKE '%INTA Oliveros%'"
).fetchone()["id"]

u_campo = cur.execute(
    "SELECT id FROM usuario WHERE email = 'campo@canndico.net'"
).fetchone()["id"]

cv_c1qcbd = cur.execute(
    "SELECT id FROM cultivar WHERE nombre_canonico = 'C1-QCBD'"
).fetchone()["id"]

fp_c1qcbd = cur.execute(
    "SELECT id FROM fuente_propagacion WHERE codigo_lote = 'ESQ-CEIS-C1QCBD-2024-01'"
).fetchone()["id"]

lote_n02_c1 = cur.execute(
    "SELECT id FROM lote_cultivo WHERE nombre LIKE '%N-02%C1-QCBD%'"
).fetchone()
lote_n02_c1_id = lote_n02_c1["id"] if lote_n02_c1 else None

# ── IDs fijos (idempotente con INSERT OR IGNORE) ──────────────────────────────

LS_C1_ID    = "ls-ceis-c1qcbd-2024-01"
MS_DESC_ID  = "ms-c1-descarte-inicial-001"
MS_SIEM_ID  = "ms-c1-siembra-n02-001"
EG_N02_C1   = "eg-n02-c1-001"

# ── Lote semilla C1-QCBD ─────────────────────────────────────────────────────
# 200 semillas adquiridas de CEIS en feb 2024, junto con los plantines N-01.

cur.execute("""
    INSERT OR IGNORE INTO lote_semilla (
        id, cultivar_id, fuente_propagacion_id, proveedor, codigo_lote,
        fecha_adquisicion, stock_inicial, fecha_vencimiento_est,
        condiciones_almacen, temperatura_almacen_c, humedad_almacen_pct,
        estado, org_id, sitio_id, notas
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
""", (
    LS_C1_ID, cv_c1qcbd, fp_c1qcbd,
    "CEIS",
    "SEM-CEIS-C1QCBD-2024-01",
    "2024-02-02",
    200,
    "2027-02-02",
    "Cámara seca, oscuridad total, 8°C, 38% HR",
    8.0, 38.0,
    "activo",
    org_canndico, sitio_inta,
    "Banco de germoplasma C1-QCBD. Adquisición conjunta con plantines CEIS ciclo N-01. "
    "Reserva para investigación y ciclos futuros."
))

# ── Descarte post-recepción ───────────────────────────────────────────────────
# 6 semillas descartadas por daño en el traslado (inspección visual feb 2024).

cur.execute("""
    INSERT OR IGNORE INTO movimiento_semilla (
        id, lote_semilla_id, fecha, tipo, cantidad, usuario_id, motivo
    ) VALUES (?, ?, ?, ?, ?, ?, ?)
""", (
    MS_DESC_ID, LS_C1_ID,
    "2024-02-09",
    "descarte",
    -6,
    u_campo,
    "Descarte post-recepción — semillas dañadas o con signos de deterioro en traslado"
))

# ── Siembra ciclo N-02 C1-QCBD ───────────────────────────────────────────────
# 30 semillas sembradas el 2025-03-15 → 28 plantas germinadas.

if lote_n02_c1_id:
    cur.execute("""
        INSERT OR IGNORE INTO movimiento_semilla (
            id, lote_semilla_id, fecha, tipo, cantidad,
            lote_cultivo_id, usuario_id, motivo
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        MS_SIEM_ID, LS_C1_ID,
        "2025-03-15",
        "siembra",
        -30,
        lote_n02_c1_id, u_campo,
        "Siembra complemento C1-QCBD ciclo N-02 — banco germoplasma CEIS"
    ))

    cur.execute("""
        INSERT OR IGNORE INTO evento_germinacion (
            id, movimiento_semilla_id, lote_cultivo_id,
            fecha_siembra, fecha_evaluacion,
            semillas_sembradas, semillas_germinadas, semillas_descartadas,
            dias_germinacion, tasa_germinacion_real, notas, usuario_id
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        EG_N02_C1, MS_SIEM_ID, lote_n02_c1_id,
        "2025-03-15", "2025-03-22",
        30, 28, 2,
        7, round(28 / 30, 3),
        "Germinación en invernadero 1, paralela al lote Aromito N-02. "
        "Temperatura 26°C, sustrato perlita/vermiculita 50/50. "
        "Tasa real: 93.3%.",
        u_campo
    ))
else:
    print("  AVISO: lote N-02 C1-QCBD no encontrado — sin movimiento de siembra.")

conn.commit()

# ── Resumen ───────────────────────────────────────────────────────────────────

print("\nSemillas cargadas.\n")
for tabla in ["lote_semilla", "movimiento_semilla", "evento_germinacion"]:
    count = cur.execute(f"SELECT COUNT(*) FROM {tabla}").fetchone()[0]
    print(f"  {tabla:<30} {count:>4} filas")

print("\nStock actual por variedad:")
for s in cur.execute(
    "SELECT variedad, codigo_lote, stock_inicial, stock_actual, estado FROM stock_semilla"
).fetchall():
    print(f"  {s['variedad']:<20} {s['codigo_lote']:<32} inicial: {s['stock_inicial']:>4}  "
          f"actual: {s['stock_actual']:>4}  [{s['estado']}]")

conn.close()
