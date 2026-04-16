"""
Script de seed: datos operativos de Canndico SRL en INTA Oliveros.
Requiere que ya se haya corrido seed_data.py y migrar_datos_reales.py.

Variedades: C1-QCBD, Original Amnesia, Deep Mandarine, Jagg Kush
Sitio: INTA Oliveros (outdoor)
Ciclos: 2 (uno completado Q3-2024, uno activo Q1-2025)

Uso:
    python seed_canndico.py
    python seed_canndico.py /ruta/a/cannabis_demo.db
"""

import sqlite3
import json
import uuid
import sys
import random
from datetime import datetime, date, timedelta

DB_PATH = sys.argv[1] if len(sys.argv) > 1 else "../cannabis_demo.db"

random.seed(77)

def uid():
    return str(uuid.uuid4())

def fecha(d):
    return d.isoformat()

def ts(dt):
    return dt.isoformat(timespec="seconds")

def js(obj):
    return json.dumps(obj, ensure_ascii=False)

conn = sqlite3.connect(DB_PATH)
conn.execute("PRAGMA foreign_keys = ON")
conn.row_factory = sqlite3.Row
cur = conn.cursor()

def insert(tabla, **kwargs):
    cols = ", ".join(kwargs.keys())
    placeholders = ", ".join(["?"] * len(kwargs))
    cur.execute(f"INSERT INTO {tabla} ({cols}) VALUES ({placeholders})", list(kwargs.values()))
    return kwargs.get("id")

# ── Obtener IDs ya existentes ─────────────────────────────────────────────────

org_canndico = cur.execute(
    "SELECT id FROM organizacion WHERE nombre = 'Canndico SRL'"
).fetchone()["id"]

sitio_inta = cur.execute(
    "SELECT id FROM sitio WHERE nombre LIKE '%INTA Oliveros%'"
).fetchone()["id"]

def get_variedad(nombre):
    row = cur.execute(
        "SELECT id FROM cultivar WHERE nombre_canonico = ?", (nombre,)
    ).fetchone()
    if not row:
        raise ValueError(f"Variedad no encontrada: {nombre}")
    return row["id"]

cv_c1qcbd   = get_variedad("C1-QCBD")
cv_amnesia  = get_variedad("Original Amnesia")
cv_mandarin = get_variedad("Deep Mandarine")
cv_jagg     = get_variedad("Jagg Kush")

# Obtener usuario técnico de BioSeed para reutilizar como operador
u_tecnico = cur.execute(
    "SELECT id FROM usuario WHERE email = 'lab@bioseed.ar'"
).fetchone()["id"]
u_operador = cur.execute(
    "SELECT id FROM usuario WHERE email = 'campo@bioseed.ar'"
).fetchone()["id"]

# ── Usuarios Canndico ─────────────────────────────────────────────────────────

u_canndico_admin = uid()
u_canndico_campo = uid()

insert("usuario", id=u_canndico_admin, email="admin@canndico.net",
    nombre="Fernando Orti", id_proveedor_auth="auth0|c001")
insert("usuario", id=u_canndico_campo, email="campo@canndico.net",
    nombre="Lucas Pereyra", id_proveedor_auth="auth0|c002")

insert("membresia_organizacion",
    usuario_id=u_canndico_admin, org_id=org_canndico, rol="admin", activo=1)
insert("membresia_organizacion",
    usuario_id=u_canndico_campo, org_id=org_canndico, rol="operador_campo", activo=1)

# ── Zonas INTA Oliveros (outdoor) ─────────────────────────────────────────────

campo_norte = uid(); campo_sur = uid()
insert("zona", id=campo_norte, sitio_id=sitio_inta, zona_padre_id=None,
    nombre="Campo Norte", nivel="campo", area_m2=2000)
insert("zona", id=campo_sur, sitio_id=sitio_inta, zona_padre_id=None,
    nombre="Campo Sur",   nivel="campo", area_m2=1800)

bloque_n1 = uid(); bloque_n2 = uid()
insert("zona", id=bloque_n1, sitio_id=sitio_inta, zona_padre_id=campo_norte,
    nombre="Bloque N1 — C1-QCBD", nivel="bloque", area_m2=500)
insert("zona", id=bloque_n2, sitio_id=sitio_inta, zona_padre_id=campo_norte,
    nombre="Bloque N2 — Original Amnesia", nivel="bloque", area_m2=500)

bloque_s1 = uid(); bloque_s2 = uid()
insert("zona", id=bloque_s1, sitio_id=sitio_inta, zona_padre_id=campo_sur,
    nombre="Bloque S1 — Deep Mandarine", nivel="bloque", area_m2=450)
insert("zona", id=bloque_s2, sitio_id=sitio_inta, zona_padre_id=campo_sur,
    nombre="Bloque S2 — Jagg Kush",      nivel="bloque", area_m2=400)

# ── Fuentes de propagación ────────────────────────────────────────────────────

fp_c1qcbd = uid()
insert("fuente_propagacion",
    id=fp_c1qcbd, cultivar_id=cv_c1qcbd,
    tipo="lote_semilla", proveedor="Canndico SRL — banco interno",
    fecha_adquisicion=fecha(date(2024, 8, 10)),
    codigo_lote="SEM-C1QCBD-2024-01",
    condiciones_almacen="Frío seco, 8°C, HR <40%",
    extra=js({"tasa_germinacion_pct": 92.0, "cantidad_semillas": 150, "humedad_pct": 6.5})
)

fp_amnesia = uid()
insert("fuente_propagacion",
    id=fp_amnesia, cultivar_id=cv_amnesia,
    tipo="lote_semilla", proveedor="Canndico SRL — banco interno",
    fecha_adquisicion=fecha(date(2024, 8, 12)),
    codigo_lote="SEM-OA-2024-01",
    condiciones_almacen="Frío seco, 8°C, HR <40%",
    extra=js({"tasa_germinacion_pct": 88.0, "cantidad_semillas": 120, "humedad_pct": 6.2})
)

fp_mandarin = uid()
insert("fuente_propagacion",
    id=fp_mandarin, cultivar_id=cv_mandarin,
    tipo="lote_semilla", proveedor="Canndico SRL — banco interno",
    fecha_adquisicion=fecha(date(2024, 8, 15)),
    codigo_lote="SEM-DM-2024-01",
    condiciones_almacen="Frío seco, 8°C, HR <40%",
    extra=js({"tasa_germinacion_pct": 90.0, "cantidad_semillas": 100, "humedad_pct": 6.8})
)

fp_jagg = uid()
insert("fuente_propagacion",
    id=fp_jagg, cultivar_id=cv_jagg,
    tipo="lote_semilla", proveedor="Kannapedia — importación",
    fecha_adquisicion=fecha(date(2024, 8, 20)),
    codigo_lote="SEM-JK-2024-01",
    condiciones_almacen="Frío seco, 8°C, HR <40%",
    extra=js({"tasa_germinacion_pct": 85.0, "cantidad_semillas": 80, "humedad_pct": 7.0})
)

# ── Plantas ───────────────────────────────────────────────────────────────────
# Ciclo A (cosechadas): C1-QCBD x10, Amnesia x8, Mandarine x8, Jagg x6
# Ciclo B (activas):   C1-QCBD x8,  Amnesia x6, Mandarine x6, Jagg x4

plantas = {
    "c1qcbd_a": [], "amnesia_a": [], "mandarin_a": [], "jagg_a": [],
    "c1qcbd_b": [], "amnesia_b": [], "mandarin_b": [], "jagg_b": [],
}

config_plantas = [
    # (key, fp, zona, tag_prefix, count, fecha_plantacion, estado, etapa)
    ("c1qcbd_a",  fp_c1qcbd,  bloque_n1, "CAN-C1-A", 10, date(2024, 9,  1), "cosechada", "cosechada"),
    ("amnesia_a", fp_amnesia, bloque_n2, "CAN-OA-A",  8, date(2024, 9,  5), "cosechada", "cosechada"),
    ("mandarin_a",fp_mandarin,bloque_s1, "CAN-DM-A",  8, date(2024, 9,  8), "cosechada", "cosechada"),
    ("jagg_a",    fp_jagg,    bloque_s2, "CAN-JK-A",  6, date(2024, 9, 10), "cosechada", "cosechada"),
    ("c1qcbd_b",  fp_c1qcbd,  bloque_n1, "CAN-C1-B",  8, date(2025, 3, 15), "activa",    "floracion"),
    ("amnesia_b", fp_amnesia, bloque_n2, "CAN-OA-B",  6, date(2025, 3, 18), "activa",    "floracion"),
    ("mandarin_b",fp_mandarin,bloque_s1, "CAN-DM-B",  6, date(2025, 3, 20), "activa",    "pre_floracion"),
    ("jagg_b",    fp_jagg,    bloque_s2, "CAN-JK-B",  4, date(2025, 3, 22), "activa",    "pre_floracion"),
]

for key, fp, zona, tag, count, fp_date, estado, etapa in config_plantas:
    for i in range(1, count + 1):
        pid = uid()
        plantas[key].append(pid)
        insert("planta",
            id=pid, fuente_propagacion_id=fp, zona_id=zona,
            codigo_tag=f"{tag}-{i:03d}",
            sexo="hembra",
            fecha_plantacion=fecha(fp_date),
            estado=estado,
            etapa_fenologica=etapa
        )

# ── Ciclos ────────────────────────────────────────────────────────────────────

ciclo_can_a = uid()
insert("ciclo_cultivo",
    id=ciclo_can_a, sitio_id=sitio_inta, cultivar_id=cv_c1qcbd,
    nombre="Canndico INTA — Ciclo Q3/Q4 2024",
    fecha_inicio=fecha(date(2024, 9, 1)),
    fecha_fin=fecha(date(2025, 1, 31)),
    estado="completado"
)

ciclo_can_b = uid()
insert("ciclo_cultivo",
    id=ciclo_can_b, sitio_id=sitio_inta, cultivar_id=cv_c1qcbd,
    nombre="Canndico INTA — Ciclo Q1/Q2 2025",
    fecha_inicio=fecha(date(2025, 3, 15)),
    fecha_fin=None,
    estado="activo"
)

# ── Lotes de cultivo ──────────────────────────────────────────────────────────

def crear_lote(ciclo_id, nombre, plantas_list, fp_cosecha, fr_cosecha, fp_plan):
    lote_id = uid()
    insert("lote_cultivo",
        id=lote_id, ciclo_cultivo_id=ciclo_id, nombre=nombre,
        fecha_cosecha_planificada=fecha(fp_plan),
        fecha_cosecha_real=fecha(fr_cosecha) if fr_cosecha else None,
        cantidad_plantas=len(plantas_list)
    )
    f_ingreso = date(2024, 9, 1) if "2024" in nombre else date(2025, 3, 15)
    for pid in plantas_list:
        insert("lote_cultivo_planta",
            lote_cultivo_id=lote_id, planta_id=pid,
            fecha_ingreso=fecha(f_ingreso),
            fecha_egreso=fecha(fr_cosecha) if fr_cosecha else None,
            motivo_egreso="cosecha" if fr_cosecha else None
        )
    return lote_id

lote_can_c1_a  = crear_lote(ciclo_can_a, "Lote C1-QCBD — Q4 2024",       plantas["c1qcbd_a"],  None, date(2025, 1, 15), date(2025, 1, 10))
lote_can_oa_a  = crear_lote(ciclo_can_a, "Lote Original Amnesia — Q4 2024", plantas["amnesia_a"], None, date(2025, 1, 20), date(2025, 1, 18))
lote_can_dm_a  = crear_lote(ciclo_can_a, "Lote Deep Mandarine — Q4 2024",   plantas["mandarin_a"],None, date(2025, 1, 22), date(2025, 1, 20))
lote_can_jk_a  = crear_lote(ciclo_can_a, "Lote Jagg Kush — Q4 2024",        plantas["jagg_a"],    None, date(2025, 1, 25), date(2025, 1, 24))

lote_can_c1_b  = crear_lote(ciclo_can_b, "Lote C1-QCBD — Q2 2025",        plantas["c1qcbd_b"],  None, None, date(2025, 7, 20))
lote_can_oa_b  = crear_lote(ciclo_can_b, "Lote Original Amnesia — Q2 2025", plantas["amnesia_b"], None, None, date(2025, 7, 25))
lote_can_dm_b  = crear_lote(ciclo_can_b, "Lote Deep Mandarine — Q2 2025",   plantas["mandarin_b"],None, None, date(2025, 7, 28))
lote_can_jk_b  = crear_lote(ciclo_can_b, "Lote Jagg Kush — Q2 2025",        plantas["jagg_b"],    None, None, date(2025, 8,  1))

# ── Lotes de cosecha ──────────────────────────────────────────────────────────

lc_c1_a = uid()
insert("lote_cosecha",
    id=lc_c1_a, lote_cultivo_id=lote_can_c1_a,
    fecha_cosecha=fecha(date(2025, 1, 15)),
    peso_fresco_kg=38.5, peso_seco_kg=8.2, humedad_pct=10.2,
    peso_trim_kg=2.1, metodo_cosecha="manual",
    usuario_operador_id=u_canndico_campo,
    notas="Cosecha outdoor temporada 2024. Condiciones climáticas favorables."
)

lc_oa_a = uid()
insert("lote_cosecha",
    id=lc_oa_a, lote_cultivo_id=lote_can_oa_a,
    fecha_cosecha=fecha(date(2025, 1, 18)),
    peso_fresco_kg=29.4, peso_seco_kg=6.1, humedad_pct=11.0,
    peso_trim_kg=1.8, metodo_cosecha="manual",
    usuario_operador_id=u_canndico_campo
)

lc_dm_a = uid()
insert("lote_cosecha",
    id=lc_dm_a, lote_cultivo_id=lote_can_dm_a,
    fecha_cosecha=fecha(date(2025, 1, 20)),
    peso_fresco_kg=24.8, peso_seco_kg=5.3, humedad_pct=10.8,
    peso_trim_kg=1.4, metodo_cosecha="manual",
    usuario_operador_id=u_canndico_campo
)

lc_jk_a = uid()
insert("lote_cosecha",
    id=lc_jk_a, lote_cultivo_id=lote_can_jk_a,
    fecha_cosecha=fecha(date(2025, 1, 24)),
    peso_fresco_kg=18.2, peso_seco_kg=3.9, humedad_pct=10.5,
    peso_trim_kg=1.0, metodo_cosecha="manual",
    usuario_operador_id=u_canndico_campo
)

# ── Muestras ──────────────────────────────────────────────────────────────────

def crear_muestra(lote_cosecha_id, codigo, fecha_rec):
    mid = uid()
    insert("muestra",
        id=mid, lote_cosecha_id=lote_cosecha_id,
        tipo_tejido="flor",
        fecha_recoleccion=fecha(fecha_rec),
        usuario_recolector_id=u_canndico_campo,
        codigo_laboratorio=codigo,
        cadena_custodia=js([{
            "transferido_a": "LabCannabis Rosario",
            "fecha": fecha(fecha_rec + timedelta(days=2)),
            "metodo": "envío_refrigerado"
        }]),
        estado="analizada"
    )
    return mid

m_c1_1 = crear_muestra(lc_c1_a, "CAN-2025-0115-C1-1", date(2025, 1, 16))
m_c1_2 = crear_muestra(lc_c1_a, "CAN-2025-0115-C1-2", date(2025, 1, 16))
m_oa_1 = crear_muestra(lc_oa_a, "CAN-2025-0118-OA-1", date(2025, 1, 19))
m_oa_2 = crear_muestra(lc_oa_a, "CAN-2025-0118-OA-2", date(2025, 1, 19))
m_dm_1 = crear_muestra(lc_dm_a, "CAN-2025-0120-DM-1", date(2025, 1, 21))
m_jk_1 = crear_muestra(lc_jk_a, "CAN-2025-0124-JK-1", date(2025, 1, 25))

# ── Resultados de laboratorio ─────────────────────────────────────────────────

def crear_resultado(muestra_id, fecha_analisis):
    rid = uid()
    insert("resultado_laboratorio",
        id=rid, muestra_id=muestra_id,
        nombre_laboratorio="LabCannabis Rosario",
        metodo="HPLC-UV",
        fecha_analisis=fecha(fecha_analisis),
        estado="validado"
    )
    return rid

def agregar_items(rid, analitos):
    for nombre, cat, valor, unidad in analitos:
        insert("item_resultado_laboratorio",
            id=uid(), resultado_lab_id=rid,
            nombre_analito=nombre, categoria_analito=cat,
            valor=round(valor, 3), unidad=unidad,
            lod=0.01, loq=0.05, sobre_loq=1, flag_qc="ok"
        )

# C1-QCBD — tipo III: CBD alto, THC bajo
rl_c1_1 = crear_resultado(m_c1_1, date(2025, 1, 22))
agregar_items(rl_c1_1, [
    ("THC",           "canabinoide", 0.19,  "%m/m"),
    ("CBD",           "canabinoide", 16.2,  "%m/m"),
    ("CBG",           "canabinoide", 0.51,  "%m/m"),
    ("THCA",          "canabinoide", 1.9,   "mg/g"),
    ("CBDA",          "canabinoide", 162.0, "mg/g"),
    ("Mirceno",       "terpeno",     0.31,  "%m/m"),
    ("Limoneno",      "terpeno",     0.14,  "%m/m"),
    ("Linalool",      "terpeno",     0.18,  "%m/m"),
    ("β-Cariofileno", "terpeno",     0.22,  "%m/m"),
    ("α-Pineno",      "terpeno",     0.08,  "%m/m"),
])

rl_c1_2 = crear_resultado(m_c1_2, date(2025, 1, 22))
agregar_items(rl_c1_2, [
    ("THC",           "canabinoide", 0.21,  "%m/m"),
    ("CBD",           "canabinoide", 15.8,  "%m/m"),
    ("CBG",           "canabinoide", 0.48,  "%m/m"),
    ("THCA",          "canabinoide", 2.1,   "mg/g"),
    ("CBDA",          "canabinoide", 158.0, "mg/g"),
    ("Mirceno",       "terpeno",     0.28,  "%m/m"),
    ("Limoneno",      "terpeno",     0.12,  "%m/m"),
    ("Linalool",      "terpeno",     0.16,  "%m/m"),
    ("β-Cariofileno", "terpeno",     0.19,  "%m/m"),
    ("α-Pineno",      "terpeno",     0.07,  "%m/m"),
])

# Original Amnesia — tipo I: THC alto, CBD bajo
rl_oa_1 = crear_resultado(m_oa_1, date(2025, 1, 25))
agregar_items(rl_oa_1, [
    ("THC",           "canabinoide", 22.4,  "%m/m"),
    ("CBD",           "canabinoide", 0.08,  "%m/m"),
    ("CBG",           "canabinoide", 0.35,  "%m/m"),
    ("THCA",          "canabinoide", 224.0, "mg/g"),
    ("Mirceno",       "terpeno",     0.18,  "%m/m"),
    ("Limoneno",      "terpeno",     0.42,  "%m/m"),
    ("β-Cariofileno", "terpeno",     0.15,  "%m/m"),
    ("Terpinoleno",   "terpeno",     0.31,  "%m/m"),
    ("α-Pineno",      "terpeno",     0.12,  "%m/m"),
])

rl_oa_2 = crear_resultado(m_oa_2, date(2025, 1, 25))
agregar_items(rl_oa_2, [
    ("THC",           "canabinoide", 21.1,  "%m/m"),
    ("CBD",           "canabinoide", 0.10,  "%m/m"),
    ("CBG",           "canabinoide", 0.29,  "%m/m"),
    ("THCA",          "canabinoide", 211.0, "mg/g"),
    ("Mirceno",       "terpeno",     0.16,  "%m/m"),
    ("Limoneno",      "terpeno",     0.39,  "%m/m"),
    ("β-Cariofileno", "terpeno",     0.13,  "%m/m"),
    ("Terpinoleno",   "terpeno",     0.28,  "%m/m"),
    ("α-Pineno",      "terpeno",     0.10,  "%m/m"),
])

# Deep Mandarine — tipo II: CBD alto, THC moderado
rl_dm_1 = crear_resultado(m_dm_1, date(2025, 1, 27))
agregar_items(rl_dm_1, [
    ("THC",           "canabinoide", 7.8,   "%m/m"),
    ("CBD",           "canabinoide", 11.4,  "%m/m"),
    ("CBG",           "canabinoide", 0.44,  "%m/m"),
    ("THCA",          "canabinoide", 78.0,  "mg/g"),
    ("CBDA",          "canabinoide", 114.0, "mg/g"),
    ("Limoneno",      "terpeno",     0.55,  "%m/m"),
    ("Mirceno",       "terpeno",     0.22,  "%m/m"),
    ("β-Cariofileno", "terpeno",     0.18,  "%m/m"),
    ("Linalool",      "terpeno",     0.09,  "%m/m"),
])

# Jagg Kush — tipo I: THC alto, índica
rl_jk_1 = crear_resultado(m_jk_1, date(2025, 1, 30))
agregar_items(rl_jk_1, [
    ("THC",           "canabinoide", 18.6,  "%m/m"),
    ("CBD",           "canabinoide", 0.12,  "%m/m"),
    ("CBG",           "canabinoide", 0.28,  "%m/m"),
    ("THCA",          "canabinoide", 186.0, "mg/g"),
    ("Mirceno",       "terpeno",     0.61,  "%m/m"),
    ("β-Cariofileno", "terpeno",     0.38,  "%m/m"),
    ("α-Humuleno",    "terpeno",     0.14,  "%m/m"),
    ("Limoneno",      "terpeno",     0.09,  "%m/m"),
])

# ── Eventos de tratamiento ────────────────────────────────────────────────────

eventos_canndico = [
    (lote_can_c1_a,  bloque_n1, "nutricion",  date(2024, 9, 15),  {"producto": "Nitromag", "dosis_ml_l": 2.5, "ec_target": 1.2, "ph_target": 6.5}),
    (lote_can_c1_a,  bloque_n1, "riego",      date(2024, 9, 20),  {"volumen_l": 800, "ec_target": 1.2, "ph_target": 6.5}),
    (lote_can_c1_a,  bloque_n1, "ipm",        date(2024,10,  5),  {"producto": "Beauveria bassiana", "principio_activo": "B. bassiana", "dosis": "2g/L", "plaga_objetivo": "trips"}),
    (lote_can_c1_a,  bloque_n1, "nutricion",  date(2024,10, 20),  {"producto": "PK Booster", "dosis_ml_l": 3.0, "ec_target": 1.6, "ph_target": 6.2}),
    (lote_can_c1_a,  bloque_n1, "poda",       date(2024,11,  1),  {"tipo": "defoliacion_parcial", "plantas_intervenidas": 10}),
    (lote_can_oa_a,  bloque_n2, "nutricion",  date(2024, 9, 18),  {"producto": "Nitromag", "dosis_ml_l": 3.0, "ec_target": 1.4, "ph_target": 6.3}),
    (lote_can_oa_a,  bloque_n2, "ipm",        date(2024,10, 10),  {"producto": "Spinosad", "principio_activo": "spinosinas", "dosis": "0.5ml/L", "plaga_objetivo": "araña roja"}),
    (lote_can_dm_a,  bloque_s1, "nutricion",  date(2024, 9, 20),  {"producto": "Nitromag", "dosis_ml_l": 2.8, "ec_target": 1.3, "ph_target": 6.4}),
    (lote_can_dm_a,  bloque_s1, "riego",      date(2024,10, 15),  {"volumen_l": 600, "ec_target": 1.5, "ph_target": 6.2}),
    (lote_can_jk_a,  bloque_s2, "nutricion",  date(2024, 9, 22),  {"producto": "Nitromag", "dosis_ml_l": 2.5, "ec_target": 1.2, "ph_target": 6.5}),
    (lote_can_c1_b,  bloque_n1, "nutricion",  date(2025, 3, 20),  {"producto": "Flora Series Grow", "dosis_ml_l": 2.5, "ec_target": 1.2, "ph_target": 6.5}),
    (lote_can_c1_b,  bloque_n1, "riego",      date(2025, 4,  1),  {"volumen_l": 600, "ec_target": 1.2, "ph_target": 6.5}),
    (lote_can_oa_b,  bloque_n2, "nutricion",  date(2025, 3, 22),  {"producto": "Flora Series Grow", "dosis_ml_l": 3.0, "ec_target": 1.4, "ph_target": 6.3}),
    (lote_can_dm_b,  bloque_s1, "riego",      date(2025, 4,  5),  {"volumen_l": 500, "ec_target": 1.3, "ph_target": 6.4}),
    (lote_can_jk_b,  bloque_s2, "conduccion", date(2025, 4, 10),  {"tecnica": "tutoreo", "notas": "soporte para ramas principales"}),
]

for lote_id, zona_id, tipo, base_fecha, params in eventos_canndico:
    dt = datetime.combine(base_fecha, datetime.min.time()).replace(hour=7)
    insert("evento_tratamiento",
        id=uid(), lote_cultivo_id=lote_id, zona_id=zona_id,
        tipo_evento=tipo, timestamp=ts(dt),
        duracion_minutos=random.choice([20, 30, 45, 60]),
        usuario_aplicador_id=u_canndico_campo,
        parametros=js(params)
    )

# ── Dispositivo sensor outdoor ────────────────────────────────────────────────

dev_inta = uid()
insert("dispositivo_sensor",
    id=dev_inta, sitio_id=sitio_inta, zona_id=campo_norte,
    tipo="temp_hr", modelo="Davis Vantage Pro 2",
    numero_serie="DVP-INTA-001",
    fecha_calibracion=fecha(date(2024, 8, 15)),
    intervalo_muestreo_segundos=600, activo=1
)

# Lecturas ambientales outdoor — 150 lecturas (50 días, 3 lecturas/día)
base_ts = datetime(2024, 10, 1, 6, 0, 0)
for i in range(150):
    dt_lec = base_ts + timedelta(hours=i * 8)
    hora = dt_lec.hour
    # Outdoor: variación estacional más amplia
    if 10 <= hora < 18:
        temp = round(random.gauss(28.0, 2.5), 1)
        hr   = round(random.gauss(52, 8), 1)
    elif hora < 10:
        temp = round(random.gauss(18.0, 2.0), 1)
        hr   = round(random.gauss(72, 6), 1)
    else:
        temp = round(random.gauss(22.0, 1.5), 1)
        hr   = round(random.gauss(62, 5), 1)

    hr = max(20, min(95, hr))
    vpd = round((1 - hr / 100) * 0.6108 * (17.27 * temp / (temp + 237.3)), 3)

    insert("lectura_ambiental",
        dispositivo_id=dev_inta, zona_id=campo_norte,
        timestamp=ts(dt_lec),
        metrica="temperatura_c", valor=temp, unidad="°C", flag_qc="ok"
    )
    insert("lectura_ambiental",
        dispositivo_id=dev_inta, zona_id=campo_norte,
        timestamp=ts(dt_lec),
        metrica="hr_pct", valor=hr, unidad="%", flag_qc="ok"
    )
    insert("lectura_ambiental",
        dispositivo_id=dev_inta, zona_id=campo_norte,
        timestamp=ts(dt_lec),
        metrica="vpd_kpa", valor=vpd, unidad="kPa",
        flag_qc="ok" if 0.5 <= vpd <= 2.5 else "sospechoso"
    )

conn.commit()

# ── Resumen ───────────────────────────────────────────────────────────────────

print("\nDatos operativos Canndico cargados.\n")
tablas = [
    "usuario", "organizacion", "sitio", "zona", "fuente_propagacion",
    "planta", "ciclo_cultivo", "lote_cultivo", "lote_cultivo_planta",
    "lote_cosecha", "muestra", "resultado_laboratorio",
    "item_resultado_laboratorio", "evento_tratamiento", "lectura_ambiental"
]
for tabla in tablas:
    count = cur.execute(f"SELECT COUNT(*) FROM {tabla}").fetchone()[0]
    print(f"  {tabla:<35} {count:>4} filas totales")

conn.close()
