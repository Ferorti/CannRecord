"""
Script: agrega columna hash_contenido a tablas clave y calcula hashes
para todos los registros existentes.

Tablas afectadas:
- resultado_laboratorio
- lote_cosecha
- hito_regulatorio
- movimiento_semilla
- lote_cultivo
- evento_tratamiento

Uso:
    python seed_hashes.py
    python seed_hashes.py /ruta/a/cannabis_demo.db
"""

import sqlite3
import hashlib
import json
import sys

DB_PATH = sys.argv[1] if len(sys.argv) > 1 else "../cannabis_demo.db"

conn = sqlite3.connect(DB_PATH)
conn.execute("PRAGMA foreign_keys = ON")
conn.row_factory = sqlite3.Row
cur = conn.cursor()

def calcular_hash(datos: dict) -> str:
    contenido = json.dumps(datos, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(contenido.encode()).hexdigest()

def agregar_columna(tabla, columna="hash_contenido"):
    try:
        cur.execute(f"ALTER TABLE {tabla} ADD COLUMN {columna} TEXT")
        print(f"  Columna '{columna}' agregada a {tabla}")
    except sqlite3.OperationalError:
        print(f"  Columna '{columna}' ya existe en {tabla} — omitiendo")

# ── Agregar columnas ──────────────────────────────────────────────────────────

tablas = [
    "resultado_laboratorio",
    "lote_cosecha",
    "hito_regulatorio",
    "movimiento_semilla",
    "lote_cultivo",
    "evento_tratamiento",
]

print("Agregando columnas hash_contenido...")
for tabla in tablas:
    agregar_columna(tabla)

conn.commit()

# ── Calcular y guardar hashes ─────────────────────────────────────────────────

print("\nCalculando hashes...")

# resultado_laboratorio
rows = cur.execute("""
    SELECT id, muestra_id, nombre_laboratorio, metodo, fecha_analisis, estado
    FROM resultado_laboratorio
""").fetchall()
for r in rows:
    h = calcular_hash({
        "id": r["id"], "muestra_id": r["muestra_id"],
        "laboratorio": r["nombre_laboratorio"], "metodo": r["metodo"],
        "fecha": r["fecha_analisis"], "estado": r["estado"]
    })
    cur.execute("UPDATE resultado_laboratorio SET hash_contenido = ? WHERE id = ?", (h, r["id"]))
print(f"  resultado_laboratorio: {len(rows)} hashes")

# lote_cosecha
rows = cur.execute("""
    SELECT id, lote_cultivo_id, fecha_cosecha, peso_fresco_kg,
           peso_seco_kg, humedad_pct, metodo_cosecha
    FROM lote_cosecha
""").fetchall()
for r in rows:
    h = calcular_hash({
        "id": r["id"], "lote_cultivo_id": r["lote_cultivo_id"],
        "fecha_cosecha": r["fecha_cosecha"],
        "peso_fresco_kg": r["peso_fresco_kg"],
        "peso_seco_kg": r["peso_seco_kg"],
        "humedad_pct": r["humedad_pct"],
        "metodo_cosecha": r["metodo_cosecha"]
    })
    cur.execute("UPDATE lote_cosecha SET hash_contenido = ? WHERE id = ?", (h, r["id"]))
print(f"  lote_cosecha: {len(rows)} hashes")

# hito_regulatorio
rows = cur.execute("""
    SELECT id, tipo_hito, fecha_hito, organismo,
           numero_expediente, resultado, ciclo_cultivo_id, lote_cultivo_id
    FROM hito_regulatorio
""").fetchall()
for r in rows:
    h = calcular_hash({
        "id": r["id"], "tipo_hito": r["tipo_hito"],
        "fecha_hito": r["fecha_hito"], "organismo": r["organismo"],
        "numero_expediente": r["numero_expediente"],
        "resultado": r["resultado"],
        "ciclo_cultivo_id": r["ciclo_cultivo_id"],
        "lote_cultivo_id": r["lote_cultivo_id"]
    })
    cur.execute("UPDATE hito_regulatorio SET hash_contenido = ? WHERE id = ?", (h, r["id"]))
print(f"  hito_regulatorio: {len(rows)} hashes")

# movimiento_semilla
rows = cur.execute("""
    SELECT id, lote_semilla_id, fecha, tipo, cantidad,
           lote_cultivo_id, usuario_id, motivo
    FROM movimiento_semilla
""").fetchall()
for r in rows:
    h = calcular_hash({
        "id": r["id"], "lote_semilla_id": r["lote_semilla_id"],
        "fecha": r["fecha"], "tipo": r["tipo"],
        "cantidad": r["cantidad"],
        "lote_cultivo_id": r["lote_cultivo_id"],
        "usuario_id": r["usuario_id"]
    })
    cur.execute("UPDATE movimiento_semilla SET hash_contenido = ? WHERE id = ?", (h, r["id"]))
print(f"  movimiento_semilla: {len(rows)} hashes")

# lote_cultivo
rows = cur.execute("""
    SELECT id, ciclo_cultivo_id, nombre, fecha_cosecha_planificada,
           fecha_cosecha_real, cantidad_plantas
    FROM lote_cultivo
""").fetchall()
for r in rows:
    h = calcular_hash({
        "id": r["id"], "ciclo_cultivo_id": r["ciclo_cultivo_id"],
        "nombre": r["nombre"],
        "fecha_cosecha_planificada": r["fecha_cosecha_planificada"],
        "fecha_cosecha_real": r["fecha_cosecha_real"],
        "cantidad_plantas": r["cantidad_plantas"]
    })
    cur.execute("UPDATE lote_cultivo SET hash_contenido = ? WHERE id = ?", (h, r["id"]))
print(f"  lote_cultivo: {len(rows)} hashes")

# evento_tratamiento
rows = cur.execute("""
    SELECT id, lote_cultivo_id, zona_id, tipo_evento,
           timestamp, duracion_minutos, usuario_aplicador_id
    FROM evento_tratamiento
""").fetchall()
for r in rows:
    h = calcular_hash({
        "id": r["id"], "lote_cultivo_id": r["lote_cultivo_id"],
        "zona_id": r["zona_id"], "tipo_evento": r["tipo_evento"],
        "timestamp": r["timestamp"],
        "duracion_minutos": r["duracion_minutos"],
        "usuario_aplicador_id": r["usuario_aplicador_id"]
    })
    cur.execute("UPDATE evento_tratamiento SET hash_contenido = ? WHERE id = ?", (h, r["id"]))
print(f"  evento_tratamiento: {len(rows)} hashes")

conn.commit()

# ── Verificación ──────────────────────────────────────────────────────────────

print("\nVerificación:")
for tabla in tablas:
    total = cur.execute(f"SELECT COUNT(*) FROM {tabla}").fetchone()[0]
    con_hash = cur.execute(
        f"SELECT COUNT(*) FROM {tabla} WHERE hash_contenido IS NOT NULL"
    ).fetchone()[0]
    sin_hash = total - con_hash
    estado = "OK" if sin_hash == 0 else f"WARN — {sin_hash} sin hash"
    print(f"  {tabla:<30} {con_hash:>4}/{total} hashes — {estado}")

print("\nHashes calculados correctamente.")
conn.close()
