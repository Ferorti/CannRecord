"""
Script de seed: gestión de semillas de Canndico.
Requiere que ya se hayan corrido todos los scripts anteriores.

Carga lotes de semilla, movimientos de stock y eventos de germinación
para las 4 variedades de Canndico en INTA Oliveros.
Coherente con las plantas y lotes de cultivo ya existentes.

Uso:
    python seed_semillas.py
    python seed_semillas.py /ruta/a/cannabis_demo.db
"""

import sqlite3
import uuid
import sys
import random
from datetime import date, timedelta

DB_PATH = sys.argv[1] if len(sys.argv) > 1 else "../cannabis_demo.db"
SCHEMA_PATH = sys.argv[2] if len(sys.argv) > 2 else "schema_semillas.sql"

random.seed(88)

def uid():
    return str(uuid.uuid4())

def fecha(d):
    return d.isoformat()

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

u_admin = cur.execute(
    "SELECT id FROM usuario WHERE email = 'admin@canndico.net'"
).fetchone()["id"]

def get_cultivar(nombre):
    return cur.execute(
        "SELECT id FROM cultivar WHERE nombre_canonico = ?", (nombre,)
    ).fetchone()["id"]

def get_fuente_propagacion(codigo):
    row = cur.execute(
        "SELECT id FROM fuente_propagacion WHERE codigo_lote = ?", (codigo,)
    ).fetchone()
    return row["id"] if row else None

def get_lotes_cultivo(nombre_patron):
    return cur.execute(
        "SELECT id, nombre, cantidad_plantas FROM lote_cultivo WHERE nombre LIKE ?",
        (f"%{nombre_patron}%",)
    ).fetchall()

# ── Configuración de variedades ───────────────────────────────────────────────

variedades_config = [
    {
        "nombre": "C1-QCBD",
        "codigo_fp": "SEM-C1QCBD-2024-01",
        "codigo_lote_sem": "SEM-C1QCBD-2024-01",
        "stock_inicial": 150,
        "temp_almacen": 8.0,
        "hr_almacen": 38.0,
        "fecha_adq": date(2024, 8, 10),
        "fecha_venc": date(2026, 8, 10),
        "lote_patron_a": "C1-QCBD — Q4 2024",
        "lote_patron_b": "C1-QCBD — Q2 2025",
        "plantas_a": 10,
        "plantas_b": 8,
        "tasa_germ_esperada": 0.92,
    },
    {
        "nombre": "Original Amnesia",
        "codigo_fp": "SEM-OA-2024-01",
        "codigo_lote_sem": "SEM-OA-2024-01",
        "stock_inicial": 120,
        "temp_almacen": 8.0,
        "hr_almacen": 40.0,
        "fecha_adq": date(2024, 8, 12),
        "fecha_venc": date(2026, 8, 12),
        "lote_patron_a": "Original Amnesia — Q4 2024",
        "lote_patron_b": "Original Amnesia — Q2 2025",
        "plantas_a": 8,
        "plantas_b": 6,
        "tasa_germ_esperada": 0.88,
    },
    {
        "nombre": "Deep Mandarine",
        "codigo_fp": "SEM-DM-2024-01",
        "codigo_lote_sem": "SEM-DM-2024-01",
        "stock_inicial": 100,
        "temp_almacen": 8.0,
        "hr_almacen": 39.0,
        "fecha_adq": date(2024, 8, 15),
        "fecha_venc": date(2026, 8, 15),
        "lote_patron_a": "Deep Mandarine — Q4 2024",
        "lote_patron_b": "Deep Mandarine — Q2 2025",
        "plantas_a": 8,
        "plantas_b": 6,
        "tasa_germ_esperada": 0.90,
    },
    {
        "nombre": "Jagg Kush",
        "codigo_fp": "SEM-JK-2024-01",
        "codigo_lote_sem": "SEM-JK-2024-01",
        "stock_inicial": 80,
        "temp_almacen": 8.0,
        "hr_almacen": 42.0,
        "fecha_adq": date(2024, 8, 20),
        "fecha_venc": date(2026, 8, 20),
        "lote_patron_a": "Jagg Kush — Q4 2024",
        "lote_patron_b": "Jagg Kush — Q2 2025",
        "plantas_a": 6,
        "plantas_b": 4,
        "tasa_germ_esperada": 0.85,
    },
]

# ── Generar datos por variedad ────────────────────────────────────────────────

for v in variedades_config:
    cultivar_id = get_cultivar(v["nombre"])
    fp_id = get_fuente_propagacion(v["codigo_fp"])

    # ── Lote semilla ──────────────────────────────────────────────────────────
    ls_id = uid()
    cur.execute("""
        INSERT INTO lote_semilla (
            id, cultivar_id, fuente_propagacion_id, proveedor, codigo_lote,
            fecha_adquisicion, stock_inicial, fecha_vencimiento_est,
            condiciones_almacen, temperatura_almacen_c, humedad_almacen_pct,
            estado, org_id, sitio_id, notas
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        ls_id, cultivar_id, fp_id,
        "Canndico SRL — banco interno" if v["nombre"] != "Jagg Kush" else "Kannapedia — importación",
        v["codigo_lote_sem"],
        fecha(v["fecha_adq"]),
        v["stock_inicial"],
        fecha(v["fecha_venc"]),
        "Cámara seca, oscuridad total, control de temperatura y HR",
        v["temp_almacen"],
        v["hr_almacen"],
        "activo",
        org_canndico,
        sitio_inta,
        f"Lote certificado {v['nombre']}. Origen: temporada 2023/2024."
    ))

    # ── Movimiento 1: descarte pre-siembra (semillas no viables) ─────────────
    # Nota: stock_inicial ya representa el ingreso base — no se genera movimiento de ingreso
    descarte_inicial = random.randint(3, 8)
    mov_descarte = uid()
    cur.execute("""
        INSERT INTO movimiento_semilla (
            id, lote_semilla_id, fecha, tipo, cantidad,
            usuario_id, motivo
        ) VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        mov_descarte, ls_id,
        fecha(v["fecha_adq"] + timedelta(days=7)),
        "descarte",
        -descarte_inicial,  # negativo
        u_campo,
        "Descarte post-recepción — semillas dañadas o con signos de deterioro"
    ))

    # ── Movimiento 3: siembra ciclo A ─────────────────────────────────────────
    # Sembramos más de las que prendieron para llegar a las plantas_a
    semillas_sembradas_a = round(v["plantas_a"] / v["tasa_germ_esperada"]) + random.randint(2, 5)
    f_siembra_a = date(2024, 8, 25)

    lotes_a = get_lotes_cultivo(v["lote_patron_a"])
    lote_a_id = lotes_a[0]["id"] if lotes_a else None

    mov_siembra_a = uid()
    cur.execute("""
        INSERT INTO movimiento_semilla (
            id, lote_semilla_id, fecha, tipo, cantidad,
            lote_cultivo_id, usuario_id, motivo
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        mov_siembra_a, ls_id,
        fecha(f_siembra_a),
        "siembra",
        -semillas_sembradas_a,  # negativo
        lote_a_id,
        u_campo,
        f"Siembra ciclo Q4-2024 — {v['nombre']}"
    ))

    # ── Evento germinación ciclo A ────────────────────────────────────────────
    tasa_real_a = round(v["plantas_a"] / semillas_sembradas_a, 3)
    cur.execute("""
        INSERT INTO evento_germinacion (
            id, movimiento_semilla_id, lote_cultivo_id,
            fecha_siembra, fecha_evaluacion,
            semillas_sembradas, semillas_germinadas, semillas_descartadas,
            dias_germinacion, tasa_germinacion_real, notas, usuario_id
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        uid(), mov_siembra_a, lote_a_id,
        fecha(f_siembra_a),
        fecha(f_siembra_a + timedelta(days=14)),
        semillas_sembradas_a,
        v["plantas_a"],
        semillas_sembradas_a - v["plantas_a"],
        random.randint(5, 9),
        tasa_real_a,
        f"Germinación en bandeja 104 celdas. Sustrato: perlita/vermiculita 50/50. "
        f"Temperatura germinador: 26°C. Tasa real: {tasa_real_a*100:.1f}% "
        f"({'dentro' if tasa_real_a >= v['tasa_germ_esperada'] - 0.05 else 'por debajo'} "
        f"de la esperada).",
        u_campo
    ))

    # ── Movimiento 4: siembra ciclo B ─────────────────────────────────────────
    semillas_sembradas_b = round(v["plantas_b"] / v["tasa_germ_esperada"]) + random.randint(1, 4)
    f_siembra_b = date(2025, 3, 1)

    lotes_b = get_lotes_cultivo(v["lote_patron_b"])
    lote_b_id = lotes_b[0]["id"] if lotes_b else None

    mov_siembra_b = uid()
    cur.execute("""
        INSERT INTO movimiento_semilla (
            id, lote_semilla_id, fecha, tipo, cantidad,
            lote_cultivo_id, usuario_id, motivo
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        mov_siembra_b, ls_id,
        fecha(f_siembra_b),
        "siembra",
        -semillas_sembradas_b,
        lote_b_id,
        u_campo,
        f"Siembra ciclo Q1/Q2-2025 — {v['nombre']}"
    ))

    # ── Evento germinación ciclo B ────────────────────────────────────────────
    tasa_real_b = round(v["plantas_b"] / semillas_sembradas_b, 3)
    cur.execute("""
        INSERT INTO evento_germinacion (
            id, movimiento_semilla_id, lote_cultivo_id,
            fecha_siembra, fecha_evaluacion,
            semillas_sembradas, semillas_germinadas, semillas_descartadas,
            dias_germinacion, tasa_germinacion_real, notas, usuario_id
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        uid(), mov_siembra_b, lote_b_id,
        fecha(f_siembra_b),
        fecha(f_siembra_b + timedelta(days=14)),
        semillas_sembradas_b,
        v["plantas_b"],
        semillas_sembradas_b - v["plantas_b"],
        random.randint(5, 8),
        tasa_real_b,
        f"Germinación ciclo Q1/Q2-2025. Temperatura germinador: 26°C. "
        f"Tasa real: {tasa_real_b*100:.1f}%.",
        u_campo
    ))

    # Verificar stock final
    stock_actual = cur.execute("""
        SELECT ls.stock_inicial + COALESCE(SUM(m.cantidad), 0) as stock
        FROM lote_semilla ls
        LEFT JOIN movimiento_semilla m ON m.lote_semilla_id = ls.id
        WHERE ls.id = ?
        GROUP BY ls.id
    """, (ls_id,)).fetchone()["stock"]

    print(f"  {v['nombre']:<20} stock inicial: {v['stock_inicial']:>4} → stock actual: {stock_actual:>4}")

conn.commit()

# ── Resumen ───────────────────────────────────────────────────────────────────

print("\nSemillas cargadas.\n")
for tabla in ["lote_semilla", "movimiento_semilla", "evento_germinacion"]:
    count = cur.execute(f"SELECT COUNT(*) FROM {tabla}").fetchone()[0]
    print(f"  {tabla:<30} {count:>4} filas")

# Stock actual via vista
print("\nStock actual por variedad:")
stocks = cur.execute("SELECT variedad, codigo_lote, stock_inicial, stock_actual, estado FROM stock_semilla").fetchall()
for s in stocks:
    print(f"  {s['variedad']:<20} {s['codigo_lote']:<25} inicial: {s['stock_inicial']:>4}  actual: {s['stock_actual']:>4}  [{s['estado']}]")

conn.close()
