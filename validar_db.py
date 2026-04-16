"""
Script de validación de integridad: cannabis_demo.db
Correr manualmente después de cualquier cambio en la DB o al regenerar desde cero.

Uso:
    python validar_db.py
    python validar_db.py /ruta/a/cannabis_demo.db

Salida:
    OK  — todo en orden
    WARN — algo inesperado pero no crítico
    FAIL — problema de integridad real
"""

import sqlite3
import json
import sys
from datetime import datetime

DB_PATH = sys.argv[1] if len(sys.argv) > 1 else "../cannabis_demo.db"

conn = sqlite3.connect(DB_PATH)
conn.row_factory = sqlite3.Row
cur = conn.cursor()

errores = 0
warnings = 0

def ok(msg):
    print(f"  OK    {msg}")

def warn(msg):
    global warnings
    warnings += 1
    print(f"  WARN  {msg}")

def fail(msg):
    global errores
    errores += 1
    print(f"  FAIL  {msg}")

def seccion(titulo):
    print(f"\n{'─'*60}")
    print(f"  {titulo}")
    print(f"{'─'*60}")

# ══════════════════════════════════════════════════════════════
# 1. TABLAS PRESENTES
# ══════════════════════════════════════════════════════════════

seccion("1. Tablas presentes")

tablas_requeridas = [
    "organizacion", "sitio", "zona", "usuario", "membresia_organizacion",
    "cultivar", "alias_cultivar", "quimiotipo_cultivar", "fuente_propagacion",
    "planta", "ciclo_cultivo", "lote_cultivo", "lote_cultivo_planta",
    "lote_cosecha", "muestra", "resultado_laboratorio",
    "item_resultado_laboratorio", "dispositivo_sensor", "lectura_ambiental",
    "evento_tratamiento", "panel_marcadores", "perfil_marcadores",
    "comparacion_identidad",
    # genómicas
    "analisis_genomico", "resultado_sexo", "resultado_quimiotipo_genomico",
    "resultado_diversidad", "cobertura_gen", "variante_gen_interes",
    "resultado_similitud_genomica",
]

tablas_existentes = {
    r[0] for r in cur.execute(
        "SELECT name FROM sqlite_master WHERE type='table'"
    ).fetchall()
}

for tabla in tablas_requeridas:
    if tabla in tablas_existentes:
        ok(tabla)
    else:
        fail(f"Tabla faltante: {tabla}")

# ══════════════════════════════════════════════════════════════
# 2. CONTEOS MÍNIMOS ESPERADOS
# ══════════════════════════════════════════════════════════════

seccion("2. Conteos mínimos")

conteos = [
    ("organizacion",                3,  3),
    ("sitio",                       3,  3),
    ("cultivar",                    8,  None),
    ("quimiotipo_cultivar",         10, None),
    ("alias_cultivar",              11, None),
    ("planta",                      80, None),
    ("ciclo_cultivo",               4,  None),
    ("lote_cultivo",                12, None),
    ("lote_cosecha",                6,  None),
    ("muestra",                     17, None),
    ("resultado_laboratorio",       10, None),
    ("item_resultado_laboratorio",  89, None),
    ("lectura_ambiental",           850, None),
    ("evento_tratamiento",          35, None),
    ("analisis_genomico",           1,  1),
    ("cobertura_gen",               19, 19),
    ("variante_gen_interes",        25, 25),
]

for tabla, minimo, exacto in conteos:
    if tabla not in tablas_existentes:
        continue
    count = cur.execute(f"SELECT COUNT(*) FROM {tabla}").fetchone()[0]
    if exacto is not None:
        if count == exacto:
            ok(f"{tabla}: {count} filas")
        else:
            fail(f"{tabla}: esperado {exacto}, encontrado {count}")
    else:
        if count >= minimo:
            ok(f"{tabla}: {count} filas (mín. {minimo})")
        else:
            fail(f"{tabla}: {count} filas, esperado mínimo {minimo}")

# ══════════════════════════════════════════════════════════════
# 3. FOREIGN KEYS HUÉRFANAS
# ══════════════════════════════════════════════════════════════

seccion("3. Foreign keys huérfanas")

fks = [
    ("sitio",              "org_id",               "organizacion",      "id"),
    ("zona",               "sitio_id",             "sitio",             "id"),
    ("cultivar",           "org_id",               "organizacion",      "id"),
    ("fuente_propagacion", "cultivar_id",           "cultivar",         "id"),
    ("planta",             "fuente_propagacion_id", "fuente_propagacion","id"),
    ("planta",             "zona_id",               "zona",             "id"),
    ("ciclo_cultivo",      "sitio_id",              "sitio",            "id"),
    ("ciclo_cultivo",      "cultivar_id",           "cultivar",         "id"),
    ("lote_cultivo",       "ciclo_cultivo_id",      "ciclo_cultivo",    "id"),
    ("lote_cosecha",       "lote_cultivo_id",       "lote_cultivo",     "id"),
    ("muestra",            "planta_id",             "planta",           "id"),
    ("muestra",            "lote_cosecha_id",       "lote_cosecha",     "id"),
    ("resultado_laboratorio", "muestra_id",         "muestra",          "id"),
    ("item_resultado_laboratorio", "resultado_lab_id", "resultado_laboratorio", "id"),
    ("analisis_genomico",  "muestra_id",            "muestra",          "id"),
    ("cobertura_gen",      "analisis_id",           "analisis_genomico","id"),
    ("variante_gen_interes","analisis_id",           "analisis_genomico","id"),
]

for tabla, col, ref_tabla, ref_col in fks:
    if tabla not in tablas_existentes or ref_tabla not in tablas_existentes:
        continue
    huerfanas = cur.execute(f"""
        SELECT COUNT(*) FROM {tabla}
        WHERE {col} IS NOT NULL
        AND {col} NOT IN (SELECT {ref_col} FROM {ref_tabla})
    """).fetchone()[0]
    if huerfanas == 0:
        ok(f"{tabla}.{col} → {ref_tabla}")
    else:
        fail(f"{tabla}.{col}: {huerfanas} referencias huérfanas a {ref_tabla}")

# ══════════════════════════════════════════════════════════════
# 4. CONSTRAINT: muestra debe tener al menos una FK
# ══════════════════════════════════════════════════════════════

seccion("4. Constraints lógicos")

sin_origen = cur.execute("""
    SELECT COUNT(*) FROM muestra
    WHERE planta_id IS NULL AND lote_cosecha_id IS NULL
""").fetchone()[0]

if sin_origen == 0:
    ok("muestra: todas tienen planta_id o lote_cosecha_id")
else:
    fail(f"muestra: {sin_origen} filas sin planta_id ni lote_cosecha_id")

plantas_sin_fuente = cur.execute("""
    SELECT COUNT(*) FROM planta
    WHERE fuente_propagacion_id NOT IN (SELECT id FROM fuente_propagacion)
""").fetchone()[0]
if plantas_sin_fuente == 0:
    ok("planta: todas tienen fuente_propagacion válida")
else:
    fail(f"planta: {plantas_sin_fuente} sin fuente_propagacion válida")

# ══════════════════════════════════════════════════════════════
# 5. JSON VÁLIDO EN COLUMNAS SERIALIZADAS
# ══════════════════════════════════════════════════════════════

seccion("5. JSON válido en columnas serializadas")

columnas_json = [
    ("fuente_propagacion", "extra"),
    ("planta",             "notas"),   # no es json, skip
    ("muestra",            "cadena_custodia"),
    ("evento_tratamiento", "parametros"),
    ("cultivar",           "extra"),
    ("perfil_marcadores",  "datos_perfil"),
]

for tabla, col in columnas_json:
    if tabla not in tablas_existentes:
        continue
    # Verificar solo filas donde la columna no es NULL
    rows = cur.execute(
        f"SELECT {col} FROM {tabla} WHERE {col} IS NOT NULL"
    ).fetchall()
    invalidos = 0
    for row in rows:
        valor = row[0]
        if not isinstance(valor, str):
            continue
        try:
            json.loads(valor)
        except (json.JSONDecodeError, ValueError):
            invalidos += 1
    if invalidos == 0:
        ok(f"{tabla}.{col}: {len(rows)} valores JSON válidos")
    else:
        fail(f"{tabla}.{col}: {invalidos} valores JSON inválidos")

# ══════════════════════════════════════════════════════════════
# 6. FECHAS CON FORMATO CORRECTO
# ══════════════════════════════════════════════════════════════

seccion("6. Formato de fechas")

fechas = [
    ("planta",         "fecha_plantacion",  "%Y-%m-%d"),
    ("ciclo_cultivo",  "fecha_inicio",      "%Y-%m-%d"),
    ("lote_cosecha",   "fecha_cosecha",     "%Y-%m-%d"),
    ("muestra",        "fecha_recoleccion", "%Y-%m-%d"),
    ("analisis_genomico", "fecha_analisis", "%Y-%m-%d"),
    ("lectura_ambiental", "timestamp",      "%Y-%m-%dT%H:%M:%S"),
]

for tabla, col, fmt in fechas:
    if tabla not in tablas_existentes:
        continue
    rows = cur.execute(
        f"SELECT {col} FROM {tabla} WHERE {col} IS NOT NULL LIMIT 200"
    ).fetchall()
    invalidas = 0
    for row in rows:
        try:
            datetime.strptime(row[0], fmt)
        except (ValueError, TypeError):
            invalidas += 1
    if invalidas == 0:
        ok(f"{tabla}.{col}: formato correcto ({fmt})")
    else:
        fail(f"{tabla}.{col}: {invalidas} fechas con formato incorrecto")

# ══════════════════════════════════════════════════════════════
# 7. DATOS DE CANNDICO COMPLETOS
# ══════════════════════════════════════════════════════════════

seccion("7. Canndico SRL — datos completos")

org = cur.execute(
    "SELECT id FROM organizacion WHERE nombre = 'Canndico SRL'"
).fetchone()

if not org:
    fail("Organización Canndico SRL no encontrada")
else:
    org_id = org["id"]
    ok("Canndico SRL encontrada")

    # Sitio
    sitio = cur.execute(
        "SELECT COUNT(*) FROM sitio WHERE org_id = ?", (org_id,)
    ).fetchone()[0]
    if sitio >= 1:
        ok(f"Sitios: {sitio}")
    else:
        fail("Canndico sin sitios")

    # Variedades
    variedades = cur.execute(
        "SELECT COUNT(*) FROM cultivar WHERE org_id = ?", (org_id,)
    ).fetchone()[0]
    if variedades >= 4:
        ok(f"Variedades: {variedades}")
    else:
        warn(f"Variedades: {variedades} (esperado ≥ 4)")

    # C1-QCBD existe
    c1 = cur.execute(
        "SELECT id FROM cultivar WHERE nombre_canonico = 'C1-QCBD'"
    ).fetchone()
    if c1:
        ok("C1-QCBD encontrada")
    else:
        fail("C1-QCBD no encontrada — revisar migrar_datos_reales.py")

    # Plantas activas de Canndico
    plantas_activas = cur.execute("""
        SELECT COUNT(DISTINCT p.id) FROM planta p
        JOIN fuente_propagacion fp ON fp.id = p.fuente_propagacion_id
        JOIN cultivar c ON c.id = fp.cultivar_id
        WHERE c.org_id = ? AND p.estado = 'activa'
    """, (org_id,)).fetchone()[0]
    if plantas_activas >= 20:
        ok(f"Plantas activas Canndico: {plantas_activas}")
    else:
        warn(f"Plantas activas Canndico: {plantas_activas} (esperado ≥ 20)")

    # Resultados de laboratorio de Canndico
    resultados = cur.execute("""
        SELECT COUNT(DISTINCT rl.id)
        FROM resultado_laboratorio rl
        JOIN muestra m ON m.id = rl.muestra_id
        JOIN lote_cosecha lcos ON lcos.id = m.lote_cosecha_id
        JOIN lote_cultivo lc ON lc.id = lcos.lote_cultivo_id
        JOIN ciclo_cultivo cc ON cc.id = lc.ciclo_cultivo_id
        JOIN sitio s ON s.id = cc.sitio_id
        WHERE s.org_id = ?
    """, (org_id,)).fetchone()[0]
    if resultados >= 4:
        ok(f"Resultados de laboratorio Canndico: {resultados}")
    else:
        warn(f"Resultados de laboratorio Canndico: {resultados} (esperado ≥ 4)")

    # Análisis genómico vinculado a C1-QCBD
    genomica = cur.execute("""
        SELECT COUNT(ag.id)
        FROM analisis_genomico ag
        JOIN muestra m ON m.id = ag.muestra_id
        JOIN planta p ON p.id = m.planta_id
        JOIN fuente_propagacion fp ON fp.id = p.fuente_propagacion_id
        JOIN cultivar c ON c.id = fp.cultivar_id
        WHERE c.nombre_canonico = 'C1-QCBD'
    """).fetchone()[0] if "analisis_genomico" in tablas_existentes else 0

    if genomica >= 1:
        ok(f"Análisis genómico C1-QCBD: {genomica}")
    else:
        fail("No hay análisis genómico vinculado a C1-QCBD")

# ══════════════════════════════════════════════════════════════
# 8. VALORES NUMÉRICOS EN RANGO
# ══════════════════════════════════════════════════════════════

seccion("8. Rangos numéricos")

# analitos en %m/m
fuera_pct = cur.execute("""
    SELECT COUNT(*) FROM item_resultado_laboratorio
    WHERE unidad = '%m/m' AND (valor < 0 OR valor > 100)
""").fetchone()[0]
if fuera_pct == 0:
    ok("analitos %m/m: todos en rango [0, 100]")
else:
    warn(f"analitos %m/m: {fuera_pct} valores fuera de rango [0, 100]")

# analitos en mg/g
fuera_mgg = cur.execute("""
    SELECT COUNT(*) FROM item_resultado_laboratorio
    WHERE unidad = 'mg/g' AND (valor < 0 OR valor > 5000)
""").fetchone()[0]
if fuera_mgg == 0:
    ok("analitos mg/g: todos en rango [0, 5000]")
else:
    warn(f"analitos mg/g: {fuera_mgg} valores fuera de rango [0, 5000]")

rangos = [
    ("lectura_ambiental",     "valor",               -20, 2000, "lecturas ambientales"),
    ("quimiotipo_cultivar",   "thc_pct_max",           0,   40, "THC máximo"),
    ("quimiotipo_cultivar",   "cbd_pct_max",           0,   30, "CBD máximo"),
    ("resultado_diversidad",  "heterocigosidad_pct",   0,  100, "heterocigosidad"),
    ("resultado_sexo",        "y_ratio",               0,    1, "Y-Ratio"),
]

for tabla, col, vmin, vmax, desc in rangos:
    if tabla not in tablas_existentes:
        continue
    fuera = cur.execute(f"""
        SELECT COUNT(*) FROM {tabla}
        WHERE {col} IS NOT NULL AND ({col} < ? OR {col} > ?)
    """, (vmin, vmax)).fetchone()[0]
    if fuera == 0:
        ok(f"{desc}: todos en rango [{vmin}, {vmax}]")
    else:
        warn(f"{desc}: {fuera} valores fuera de rango [{vmin}, {vmax}]")

# ══════════════════════════════════════════════════════════════
# RESUMEN FINAL
# ══════════════════════════════════════════════════════════════

print(f"\n{'═'*60}")
if errores == 0 and warnings == 0:
    print(f"  ✓  Todo OK — base de datos íntegra")
elif errores == 0:
    print(f"  ⚠  {warnings} warning(s) — revisar pero no crítico")
else:
    print(f"  ✗  {errores} error(s), {warnings} warning(s) — requiere corrección")
print(f"{'═'*60}\n")

conn.close()
sys.exit(1 if errores > 0 else 0)
