"""
Script de seed: pobla la base de datos cannabis_demo.db con datos fake realistas.
Ejecutar desde la misma carpeta donde está el archivo .db o pasarle el path.

Uso:
    python seed_data.py
    python seed_data.py /ruta/a/cannabis_demo.db
"""

import sqlite3
import json
import uuid
import sys
from datetime import datetime, date, timedelta
import random

# ── configuración ─────────────────────────────────────────────────────────────

DB_PATH = sys.argv[1] if len(sys.argv) > 1 else "cannabis_demo.db"
SCHEMA_PATH = sys.argv[2] if len(sys.argv) > 2 else "esquema_cannabis_sqlite.sql"

random.seed(42)  # reproducibilidad

def uid():
    return str(uuid.uuid4())

def fecha(d: date) -> str:
    return d.isoformat()

def ts(dt: datetime) -> str:
    return dt.isoformat(timespec="seconds")

def js(obj) -> str:
    return json.dumps(obj, ensure_ascii=False)

hoy = date(2025, 6, 1)

# ── conexión y schema ─────────────────────────────────────────────────────────

conn = sqlite3.connect(DB_PATH)
conn.execute("PRAGMA foreign_keys = ON")
cur = conn.cursor()

with open(SCHEMA_PATH) as f:
    conn.executescript(f.read())

# ── helpers ───────────────────────────────────────────────────────────────────

def insert(tabla, **kwargs):
    cols = ", ".join(kwargs.keys())
    placeholders = ", ".join(["?"] * len(kwargs))
    cur.execute(f"INSERT INTO {tabla} ({cols}) VALUES ({placeholders})", list(kwargs.values()))
    return kwargs.get("id")

# ══════════════════════════════════════════════════════════════════════════════
# 0. USUARIOS
# ══════════════════════════════════════════════════════════════════════════════

u_admin   = uid()
u_tecnico = uid()
u_operador = uid()

insert("usuario", id=u_admin,    email="admin@bioseed.ar",    nombre="Valentina Crespo",    id_proveedor_auth="auth0|001")
insert("usuario", id=u_tecnico,  email="lab@bioseed.ar",      nombre="Nicolás Ferreyra",    id_proveedor_auth="auth0|002")
insert("usuario", id=u_operador, email="campo@bioseed.ar",    nombre="Rodrigo Villanueva",  id_proveedor_auth="auth0|003")

# ══════════════════════════════════════════════════════════════════════════════
# 1. ORGANIZACIÓN Y SITIO
# ══════════════════════════════════════════════════════════════════════════════

org_id = uid()
insert("organizacion",
    id=org_id, nombre="BioSeed Argentina SRL",
    pais="Argentina", region="Santa Fe", plan="profesional"
)

sitio_id = uid()
insert("sitio",
    id=sitio_id, org_id=org_id,
    nombre="Instalación Oliveros", tipo="indoor",
    direccion="Ruta Nacional 11 km 353, Oliveros, Santa Fe",
    latitud=-32.9641, longitud=-60.8612
)

insert("membresia_organizacion", usuario_id=u_admin,    org_id=org_id, rol="admin",          activo=1)
insert("membresia_organizacion", usuario_id=u_tecnico,  org_id=org_id, rol="tecnico",        activo=1)
insert("membresia_organizacion", usuario_id=u_operador, org_id=org_id, rol="operador_campo", activo=1)

# ══════════════════════════════════════════════════════════════════════════════
# 2. ZONAS (sala → sector → banco)
# ══════════════════════════════════════════════════════════════════════════════

sala_a = uid(); sala_b = uid()
insert("zona", id=sala_a, sitio_id=sitio_id, zona_padre_id=None, nombre="Sala A — Vegetativo", nivel="sala",   area_m2=80)
insert("zona", id=sala_b, sitio_id=sitio_id, zona_padre_id=None, nombre="Sala B — Floración",  nivel="sala",   area_m2=120)

sec_a1 = uid(); sec_a2 = uid()
insert("zona", id=sec_a1, sitio_id=sitio_id, zona_padre_id=sala_a, nombre="Sector A1", nivel="sector", area_m2=40)
insert("zona", id=sec_a2, sitio_id=sitio_id, zona_padre_id=sala_a, nombre="Sector A2", nivel="sector", area_m2=40)

sec_b1 = uid(); sec_b2 = uid()
insert("zona", id=sec_b1, sitio_id=sitio_id, zona_padre_id=sala_b, nombre="Sector B1", nivel="sector", area_m2=60)
insert("zona", id=sec_b2, sitio_id=sitio_id, zona_padre_id=sala_b, nombre="Sector B2", nivel="sector", area_m2=60)

banco_a1 = uid(); banco_a2 = uid()
insert("zona", id=banco_a1, sitio_id=sitio_id, zona_padre_id=sec_a1, nombre="Banco A1-1", nivel="banco", area_m2=8)
insert("zona", id=banco_a2, sitio_id=sitio_id, zona_padre_id=sec_a1, nombre="Banco A1-2", nivel="banco", area_m2=8)

banco_b1 = uid(); banco_b2 = uid(); banco_b3 = uid()
insert("zona", id=banco_b1, sitio_id=sitio_id, zona_padre_id=sec_b1, nombre="Banco B1-1", nivel="banco", area_m2=12)
insert("zona", id=banco_b2, sitio_id=sitio_id, zona_padre_id=sec_b1, nombre="Banco B1-2", nivel="banco", area_m2=12)
insert("zona", id=banco_b3, sitio_id=sitio_id, zona_padre_id=sec_b2, nombre="Banco B2-1", nivel="banco", area_m2=12)

# ══════════════════════════════════════════════════════════════════════════════
# 3. CULTIVARES Y QUIMIOTIPOS
# ══════════════════════════════════════════════════════════════════════════════

# Cultivar 1: CBD dominante — tipo III
cv_pampa_cbd = uid()
insert("cultivar",
    id=cv_pampa_cbd, org_id=org_id,
    nombre_canonico="Pampa CBD",
    nombre_criador="BioSeed Argentina",
    url_criador="https://bioseed.ar/cultivares/pampa-cbd",
    notas="Línea estabilizada de alto CBD seleccionada en Oliveros desde 2021. Alta tolerancia a humedad relativa elevada."
)

# Quimiotipos para Pampa CBD: principalmente tipo III, con fenotipo II documentado
qc1 = uid(); qc2 = uid()
insert("quimiotipo_cultivar", id=qc1, cultivar_id=cv_pampa_cbd,
    quimiotipo="tipo_iii", thc_pct_min=0.1, thc_pct_max=0.3, cbd_pct_min=14.0, cbd_pct_max=18.0,
    notas="Fenotipo dominante — >85% de individuos bajo condiciones estándar")
insert("quimiotipo_cultivar", id=qc2, cultivar_id=cv_pampa_cbd,
    quimiotipo="tipo_ii", thc_pct_min=1.5, thc_pct_max=4.0, cbd_pct_min=8.0, cbd_pct_max=12.0,
    notas="Fenotipo minoritario — aparece bajo condiciones de estrés hídrico sostenido")

# Aliases Pampa CBD
insert("alias_cultivar", id=uid(), cultivar_id=cv_pampa_cbd, alias="PCBD-22",       fuente="regulatorio")
insert("alias_cultivar", id=uid(), cultivar_id=cv_pampa_cbd, alias="Pampa White",   fuente="mercado")

# Cultivar 2: THC/terpeno — tipo I
cv_norte_kush = uid()
insert("cultivar",
    id=cv_norte_kush, org_id=org_id,
    nombre_canonico="Norte Kush",
    nombre_criador="BioSeed Argentina",
    url_criador="https://bioseed.ar/cultivares/norte-kush",
    notas="Híbrido índica desarrollado para condiciones de interior. Perfil terpénico con mirceno y limoneno predominantes."
)

qc3 = uid(); qc4 = uid()
insert("quimiotipo_cultivar", id=qc3, cultivar_id=cv_norte_kush,
    quimiotipo="tipo_i", thc_pct_min=18.0, thc_pct_max=24.0, cbd_pct_min=0.05, cbd_pct_max=0.2,
    notas="Fenotipo estándar bajo fotoperiodo 12/12")
insert("quimiotipo_cultivar", id=qc4, cultivar_id=cv_norte_kush,
    quimiotipo="tipo_i", thc_pct_min=14.0, thc_pct_max=18.0, cbd_pct_min=0.1, cbd_pct_max=0.4,
    notas="Fenotipo bajo rendimiento — asociado a estrés térmico en floración temprana")

insert("alias_cultivar", id=uid(), cultivar_id=cv_norte_kush, alias="NK-F1",       fuente="criador")
insert("alias_cultivar", id=uid(), cultivar_id=cv_norte_kush, alias="Kush del Norte", fuente="mercado")

# ══════════════════════════════════════════════════════════════════════════════
# 4. FUENTES DE PROPAGACIÓN
# ══════════════════════════════════════════════════════════════════════════════

fp_madre_cbd = uid()
insert("fuente_propagacion",
    id=fp_madre_cbd, cultivar_id=cv_pampa_cbd,
    tipo="planta_madre", proveedor="BioSeed — línea interna",
    fecha_adquisicion=fecha(date(2023, 3, 10)),
    codigo_lote="PM-PCBD-001",
    condiciones_almacen="Sala A, fotoperiodo 18/6, 24°C",
    extra=js({"edad_semanas": 110, "testeo_patogenos": True, "fecha_ultimo_corte": "2025-05-01"})
)

fp_esquejes_cbd = uid()
insert("fuente_propagacion",
    id=fp_esquejes_cbd, cultivar_id=cv_pampa_cbd,
    tipo="lote_esqueje", proveedor="BioSeed — propagación interna",
    fecha_adquisicion=fecha(date(2024, 9, 15)),
    codigo_lote="ESQ-PCBD-2024-03",
    condiciones_almacen="Cámara de enraizamiento, 26°C, HR 85%",
    extra=js({"fecha_corte": "2024-09-15", "dias_enraizamiento": 12, "tasa_supervivencia_pct": 94.0})
)

fp_esquejes_nk = uid()
insert("fuente_propagacion",
    id=fp_esquejes_nk, cultivar_id=cv_norte_kush,
    tipo="lote_esqueje", proveedor="BioSeed — propagación interna",
    fecha_adquisicion=fecha(date(2024, 9, 20)),
    codigo_lote="ESQ-NK-2024-02",
    condiciones_almacen="Cámara de enraizamiento, 26°C, HR 85%",
    extra=js({"fecha_corte": "2024-09-20", "dias_enraizamiento": 14, "tasa_supervivencia_pct": 89.5})
)

# ══════════════════════════════════════════════════════════════════════════════
# 5. PLANTAS (24 en total: 14 Pampa CBD + 10 Norte Kush)
# ══════════════════════════════════════════════════════════════════════════════

plantas_cbd = []
plantas_nk  = []

# Pampa CBD — Ciclo A (ya cosechadas)
for i in range(1, 9):
    pid = uid()
    plantas_cbd.append(pid)
    insert("planta",
        id=pid,
        fuente_propagacion_id=fp_esquejes_cbd,
        zona_id=banco_b1,
        codigo_tag=f"PCBD-A-{i:03d}",
        sexo="hembra",
        fecha_plantacion=fecha(date(2024, 10, 5)),
        estado="cosechada",
        etapa_fenologica="cosechada"
    )

# Pampa CBD — Ciclo B (activas en floración)
for i in range(9, 15):
    pid = uid()
    plantas_cbd.append(pid)
    insert("planta",
        id=pid,
        fuente_propagacion_id=fp_esquejes_cbd,
        zona_id=banco_b2,
        codigo_tag=f"PCBD-B-{i:03d}",
        sexo="hembra",
        fecha_plantacion=fecha(date(2025, 3, 10)),
        estado="activa",
        etapa_fenologica="floracion"
    )

# Norte Kush — Ciclo A (cosechadas)
for i in range(1, 7):
    pid = uid()
    plantas_nk.append(pid)
    insert("planta",
        id=pid,
        fuente_propagacion_id=fp_esquejes_nk,
        zona_id=banco_b3,
        codigo_tag=f"NK-A-{i:03d}",
        sexo="hembra",
        fecha_plantacion=fecha(date(2024, 10, 12)),
        estado="cosechada",
        etapa_fenologica="cosechada"
    )

# Norte Kush — Ciclo B (activas, pre-floración)
for i in range(7, 11):
    pid = uid()
    plantas_nk.append(pid)
    insert("planta",
        id=pid,
        fuente_propagacion_id=fp_esquejes_nk,
        zona_id=banco_b3,
        codigo_tag=f"NK-B-{i:03d}",
        sexo="hembra",
        fecha_plantacion=fecha(date(2025, 3, 18)),
        estado="activa",
        etapa_fenologica="pre_floracion"
    )

# ══════════════════════════════════════════════════════════════════════════════
# 6. CICLOS Y LOTES
# ══════════════════════════════════════════════════════════════════════════════

# Ciclo A — completado
ciclo_a = uid()
insert("ciclo_cultivo",
    id=ciclo_a, sitio_id=sitio_id, cultivar_id=cv_pampa_cbd,
    nombre="Ciclo A — Pampa CBD / Norte Kush Q4-2024",
    fecha_inicio=fecha(date(2024, 10, 1)),
    fecha_fin=fecha(date(2025, 2, 15)),
    estado="completado"
)

# Ciclo B — activo
ciclo_b = uid()
insert("ciclo_cultivo",
    id=ciclo_b, sitio_id=sitio_id, cultivar_id=cv_pampa_cbd,
    nombre="Ciclo B — Pampa CBD / Norte Kush Q1-2025",
    fecha_inicio=fecha(date(2025, 3, 1)),
    fecha_fin=None,
    estado="activo"
)

# Lotes del ciclo A
lote_a_cbd = uid()
insert("lote_cultivo",
    id=lote_a_cbd, ciclo_cultivo_id=ciclo_a,
    nombre="Lote A — Pampa CBD",
    fecha_cosecha_planificada=fecha(date(2025, 2, 1)),
    fecha_cosecha_real=fecha(date(2025, 2, 8)),
    cantidad_plantas=8
)
for pid in plantas_cbd[:8]:
    insert("lote_cultivo_planta",
        lote_cultivo_id=lote_a_cbd, planta_id=pid,
        fecha_ingreso=fecha(date(2024, 10, 5)),
        fecha_egreso=fecha(date(2025, 2, 8)),
        motivo_egreso="cosecha"
    )

lote_a_nk = uid()
insert("lote_cultivo",
    id=lote_a_nk, ciclo_cultivo_id=ciclo_a,
    nombre="Lote A — Norte Kush",
    fecha_cosecha_planificada=fecha(date(2025, 2, 10)),
    fecha_cosecha_real=fecha(date(2025, 2, 14)),
    cantidad_plantas=6
)
for pid in plantas_nk[:6]:
    insert("lote_cultivo_planta",
        lote_cultivo_id=lote_a_nk, planta_id=pid,
        fecha_ingreso=fecha(date(2024, 10, 12)),
        fecha_egreso=fecha(date(2025, 2, 14)),
        motivo_egreso="cosecha"
    )

# Lotes del ciclo B (activos)
lote_b_cbd = uid()
insert("lote_cultivo",
    id=lote_b_cbd, ciclo_cultivo_id=ciclo_b,
    nombre="Lote B — Pampa CBD",
    fecha_cosecha_planificada=fecha(date(2025, 7, 15)),
    cantidad_plantas=6
)
for pid in plantas_cbd[8:]:
    insert("lote_cultivo_planta",
        lote_cultivo_id=lote_b_cbd, planta_id=pid,
        fecha_ingreso=fecha(date(2025, 3, 10))
    )

lote_b_nk = uid()
insert("lote_cultivo",
    id=lote_b_nk, ciclo_cultivo_id=ciclo_b,
    nombre="Lote B — Norte Kush",
    fecha_cosecha_planificada=fecha(date(2025, 7, 25)),
    cantidad_plantas=4
)
for pid in plantas_nk[6:]:
    insert("lote_cultivo_planta",
        lote_cultivo_id=lote_b_nk, planta_id=pid,
        fecha_ingreso=fecha(date(2025, 3, 18))
    )

# ══════════════════════════════════════════════════════════════════════════════
# 7. LOTES DE COSECHA
# ══════════════════════════════════════════════════════════════════════════════

lc_cbd = uid()
insert("lote_cosecha",
    id=lc_cbd, lote_cultivo_id=lote_a_cbd,
    fecha_cosecha=fecha(date(2025, 2, 8)),
    peso_fresco_kg=14.2, peso_seco_kg=3.1, humedad_pct=9.4,
    peso_trim_kg=0.8, metodo_cosecha="manual",
    usuario_operador_id=u_operador,
    notas="Cosecha anticipada 7 días por presión de humedad en semana 8."
)

lc_nk = uid()
insert("lote_cosecha",
    id=lc_nk, lote_cultivo_id=lote_a_nk,
    fecha_cosecha=fecha(date(2025, 2, 14)),
    peso_fresco_kg=11.8, peso_seco_kg=2.6, humedad_pct=10.1,
    peso_trim_kg=0.6, metodo_cosecha="manual",
    usuario_operador_id=u_operador
)

# ══════════════════════════════════════════════════════════════════════════════
# 8. MUESTRAS
# ══════════════════════════════════════════════════════════════════════════════

# Muestras de lote cosecha (para laboratorio)
m_cbd_flor1  = uid(); m_cbd_flor2 = uid()
m_nk_flor1   = uid(); m_nk_flor2  = uid()

for mid, lc_id, cod in [
    (m_cbd_flor1, lc_cbd,  "BS-2025-0201"),
    (m_cbd_flor2, lc_cbd,  "BS-2025-0202"),
    (m_nk_flor1,  lc_nk,  "BS-2025-0210"),
    (m_nk_flor2,  lc_nk,  "BS-2025-0211"),
]:
    insert("muestra",
        id=mid, lote_cosecha_id=lc_id,
        tipo_tejido="flor",
        fecha_recoleccion=fecha(date(2025, 2, 10) if "CBD" in cod or "0201" in cod or "0202" in cod else date(2025, 2, 15)),
        usuario_recolector_id=u_tecnico,
        codigo_laboratorio=cod,
        cadena_custodia=js([{"transferido_a": "LabCannabis Rosario", "fecha": "2025-02-12", "metodo": "envío_refrigerado"}]),
        estado="analizada"
    )

# Muestras de planta individual (control de calidad en floración del ciclo B)
m_planta_cbd = []; m_planta_nk = []
for i, pid in enumerate(plantas_cbd[8:11]):   # 3 plantas activas CBD
    mid = uid(); m_planta_cbd.append(mid)
    insert("muestra",
        id=mid, planta_id=pid,
        tipo_tejido="flor",
        fecha_recoleccion=fecha(date(2025, 5, 20)),
        usuario_recolector_id=u_tecnico,
        codigo_laboratorio=f"BS-2025-0520-CBD{i+1}",
        estado="recibida"
    )

for i, pid in enumerate(plantas_nk[6:8]):     # 2 plantas activas NK
    mid = uid(); m_planta_nk.append(mid)
    insert("muestra",
        id=mid, planta_id=pid,
        tipo_tejido="flor",
        fecha_recoleccion=fecha(date(2025, 5, 22)),
        usuario_recolector_id=u_tecnico,
        codigo_laboratorio=f"BS-2025-0522-NK{i+1}",
        estado="enviada"
    )

# Muestras de hoja para genómica
m_gen_cbd = uid(); m_gen_nk = uid()
insert("muestra", id=m_gen_cbd, planta_id=plantas_cbd[0], tipo_tejido="hoja",
    fecha_recoleccion=fecha(date(2024, 10, 20)),
    usuario_recolector_id=u_tecnico,
    codigo_laboratorio="GEN-PCBD-001", estado="analizada")
insert("muestra", id=m_gen_nk, planta_id=plantas_nk[0], tipo_tejido="hoja",
    fecha_recoleccion=fecha(date(2024, 10, 22)),
    usuario_recolector_id=u_tecnico,
    codigo_laboratorio="GEN-NK-001", estado="analizada")

# ══════════════════════════════════════════════════════════════════════════════
# 9. RESULTADOS DE LABORATORIO
# ══════════════════════════════════════════════════════════════════════════════

def crear_resultado(muestra_id, lab, metodo, fecha_analisis):
    rid = uid()
    insert("resultado_laboratorio",
        id=rid, muestra_id=muestra_id,
        nombre_laboratorio=lab, metodo=metodo,
        fecha_analisis=fecha(fecha_analisis),
        estado="validado"
    )
    return rid

rl_cbd1 = crear_resultado(m_cbd_flor1, "LabCannabis Rosario", "HPLC-UV", date(2025, 2, 18))
rl_cbd2 = crear_resultado(m_cbd_flor2, "LabCannabis Rosario", "HPLC-UV", date(2025, 2, 18))
rl_nk1  = crear_resultado(m_nk_flor1,  "LabCannabis Rosario", "HPLC-UV", date(2025, 2, 20))
rl_nk2  = crear_resultado(m_nk_flor2,  "LabCannabis Rosario", "HPLC-UV", date(2025, 2, 20))

# Items de resultados — cannabinoides y terpenos con variación realista
def items_cbd(rid, thc, cbd, cbg, mirceno, limoneno, linalool):
    datos = [
        ("THC",      "canabinoide", thc,     "%m/m", 0.01, 0.05),
        ("CBD",      "canabinoide", cbd,     "%m/m", 0.01, 0.05),
        ("CBG",      "canabinoide", cbg,     "%m/m", 0.01, 0.03),
        ("THCA",     "canabinoide", thc*10,  "mg/g",  0.1,  0.5),
        ("CBDA",     "canabinoide", cbd*10,  "mg/g",  0.1,  0.5),
        ("Mirceno",  "terpeno", mirceno,  "%m/m", 0.001, 0.005),
        ("Limoneno", "terpeno", limoneno, "%m/m", 0.001, 0.005),
        ("Linalool", "terpeno", linalool, "%m/m", 0.001, 0.005),
        ("β-Cariofileno", "terpeno", round(random.uniform(0.08, 0.18), 3), "%m/m", 0.001, 0.005),
    ]
    for nombre, cat, valor, unidad, lod, loq in datos:
        insert("item_resultado_laboratorio",
            id=uid(), resultado_lab_id=rid,
            nombre_analito=nombre, categoria_analito=cat,
            valor=round(valor, 3), unidad=unidad,
            lod=lod, loq=loq, sobre_loq=1, flag_qc="ok"
        )

def items_nk(rid, thc, cbd, cbg, mirceno, limoneno):
    datos = [
        ("THC",      "canabinoide", thc,    "%m/m", 0.01, 0.05),
        ("CBD",      "canabinoide", cbd,    "%m/m", 0.01, 0.05),
        ("CBG",      "canabinoide", cbg,    "%m/m", 0.01, 0.03),
        ("THCA",     "canabinoide", thc*10, "mg/g",  0.1,  0.5),
        ("Mirceno",  "terpeno", mirceno,  "%m/m", 0.001, 0.005),
        ("Limoneno", "terpeno", limoneno, "%m/m", 0.001, 0.005),
        ("β-Cariofileno", "terpeno", round(random.uniform(0.25, 0.45), 3), "%m/m", 0.001, 0.005),
        ("α-Humuleno",    "terpeno", round(random.uniform(0.05, 0.15), 3), "%m/m", 0.001, 0.005),
    ]
    for nombre, cat, valor, unidad, lod, loq in datos:
        insert("item_resultado_laboratorio",
            id=uid(), resultado_lab_id=rid,
            nombre_analito=nombre, categoria_analito=cat,
            valor=round(valor, 3), unidad=unidad,
            lod=lod, loq=loq, sobre_loq=1, flag_qc="ok"
        )

items_cbd(rl_cbd1, thc=0.18, cbd=15.4, cbg=0.42, mirceno=0.21, limoneno=0.09, linalool=0.14)
items_cbd(rl_cbd2, thc=0.21, cbd=14.8, cbg=0.38, mirceno=0.19, limoneno=0.11, linalool=0.12)
items_nk(rl_nk1,   thc=21.3, cbd=0.09, cbg=0.31, mirceno=0.54, limoneno=0.22)
items_nk(rl_nk2,   thc=19.8, cbd=0.11, cbg=0.28, mirceno=0.49, limoneno=0.19)

# ══════════════════════════════════════════════════════════════════════════════
# 10. EVENTOS DE TRATAMIENTO
# ══════════════════════════════════════════════════════════════════════════════

eventos = [
    # (lote_id, zona_id, tipo, fecha_inicio, offset_dias, parámetros)
    (lote_a_cbd, banco_b1, "nutricion",   date(2024,10,10), 0,   {"producto": "Flora Series Grow",  "dosis_ml_l": 3.0, "ec_target": 1.4, "ph_target": 6.0}),
    (lote_a_cbd, banco_b1, "riego",       date(2024,10,10), 0,   {"volumen_l": 120, "ec_target": 1.4, "ph_target": 6.0}),
    (lote_a_cbd, banco_b1, "nutricion",   date(2024,11, 5), 0,   {"producto": "Flora Series Bloom", "dosis_ml_l": 4.0, "ec_target": 1.8, "ph_target": 6.1}),
    (lote_a_cbd, banco_b1, "cambio_luz",  date(2024,11, 5), 0,   {"fotoperiodo_anterior": "18/6", "fotoperiodo_nuevo": "12/12", "motivo": "inicio_floracion"}),
    (lote_a_cbd, banco_b1, "ipm",         date(2024,11,20), 0,   {"producto": "Beauveria bassiana", "principio_activo": "B. bassiana", "dosis": "2g/L", "plaga_objetivo": "trips"}),
    (lote_a_cbd, banco_b1, "poda",        date(2024,12, 1), 0,   {"tipo": "lollipopping", "plantas_intervenidas": 8}),
    (lote_a_cbd, banco_b1, "riego",       date(2024,12,10), 0,   {"volumen_l": 100, "ec_target": 2.0, "ph_target": 6.0}),
    (lote_a_cbd, banco_b1, "nutricion",   date(2025, 1, 5), 0,   {"producto": "Ripen", "dosis_ml_l": 2.0, "ec_target": 1.2, "ph_target": 6.2}),
    (lote_a_nk,  banco_b3, "nutricion",   date(2024,10,15), 0,   {"producto": "Flora Series Grow",  "dosis_ml_l": 3.5, "ec_target": 1.6, "ph_target": 5.9}),
    (lote_a_nk,  banco_b3, "cambio_luz",  date(2024,11,10), 0,   {"fotoperiodo_anterior": "18/6", "fotoperiodo_nuevo": "12/12", "motivo": "inicio_floracion"}),
    (lote_a_nk,  banco_b3, "ipm",         date(2024,12, 5), 0,   {"producto": "Spinosad", "principio_activo": "spinosinas", "dosis": "0.5ml/L", "plaga_objetivo": "trips"}),
    (lote_a_nk,  banco_b3, "poda",        date(2024,12,10), 0,   {"tipo": "defoliacion_parcial", "plantas_intervenidas": 6}),
    (lote_b_cbd, banco_b2, "nutricion",   date(2025, 3,15), 0,   {"producto": "Flora Series Grow",  "dosis_ml_l": 2.8, "ec_target": 1.3, "ph_target": 6.0}),
    (lote_b_cbd, banco_b2, "riego",       date(2025, 3,20), 0,   {"volumen_l": 80, "ec_target": 1.3, "ph_target": 6.0}),
    (lote_b_cbd, banco_b2, "trasplante",  date(2025, 4, 1), 0,   {"contenedor_origen": "almacigo_4L", "contenedor_destino": "maceta_15L"}),
    (lote_b_cbd, banco_b2, "conduccion",  date(2025, 4,15), 0,   {"tecnica": "SCROG", "altura_malla_cm": 40}),
    (lote_b_nk,  banco_b3, "nutricion",   date(2025, 3,20), 0,   {"producto": "Flora Series Grow",  "dosis_ml_l": 3.2, "ec_target": 1.5, "ph_target": 5.9}),
    (lote_b_nk,  banco_b3, "trasplante",  date(2025, 4, 5), 0,   {"contenedor_origen": "almacigo_4L", "contenedor_destino": "maceta_15L"}),
    (lote_b_nk,  banco_b3, "conduccion",  date(2025, 4,20), 0,   {"tecnica": "LST", "notas": "doblado lateral semana 5"}),
    (lote_b_nk,  banco_b3, "riego",       date(2025, 5, 1), 0,   {"volumen_l": 60, "ec_target": 1.5, "ph_target": 5.9}),
]

for lote_id, zona_id, tipo, base_fecha, offset, params in eventos:
    dt = datetime.combine(base_fecha + timedelta(days=offset), datetime.min.time()).replace(hour=8)
    insert("evento_tratamiento",
        id=uid(), lote_cultivo_id=lote_id, zona_id=zona_id,
        tipo_evento=tipo,
        timestamp=ts(dt),
        duracion_minutos=random.choice([15, 20, 30, 45]),
        usuario_aplicador_id=u_operador,
        parametros=js(params)
    )

# ══════════════════════════════════════════════════════════════════════════════
# 11. DISPOSITIVOS SENSOR Y LECTURAS AMBIENTALES
# ══════════════════════════════════════════════════════════════════════════════

dev_b1 = uid(); dev_b2 = uid()
insert("dispositivo_sensor",
    id=dev_b1, sitio_id=sitio_id, zona_id=sala_b,
    tipo="temp_hr", modelo="SHT31-D", numero_serie="SHT-0041",
    fecha_calibracion=fecha(date(2024, 9, 1)),
    intervalo_muestreo_segundos=300, activo=1
)
insert("dispositivo_sensor",
    id=dev_b2, sitio_id=sitio_id, zona_id=sala_b,
    tipo="co2", modelo="SCD40", numero_serie="SCD-0012",
    fecha_calibracion=fecha(date(2024, 9, 1)),
    intervalo_muestreo_segundos=300, activo=1
)

# 200 lecturas: 100 de temp/hr + 100 de co2, distribuidas en 10 días del ciclo A
base_ts = datetime(2024, 12, 1, 0, 0, 0)
for i in range(100):
    dt_lectura = base_ts + timedelta(hours=i * 2.4)
    # Temperatura: ciclo día/noche — más alta durante "día" (horas 6-22)
    hora = dt_lectura.hour
    if 6 <= hora < 22:
        temp = round(random.gauss(24.5, 0.8), 1)
        hr   = round(random.gauss(58, 4), 1)
    else:
        temp = round(random.gauss(21.0, 0.6), 1)
        hr   = round(random.gauss(65, 3), 1)
    vpd = round((1 - hr / 100) * 0.6108 * (17.27 * temp / (temp + 237.3)), 3)

    insert("lectura_ambiental",
        dispositivo_id=dev_b1, zona_id=sala_b,
        timestamp=ts(dt_lectura),
        metrica="temperatura_c", valor=temp, unidad="°C", flag_qc="ok"
    )
    insert("lectura_ambiental",
        dispositivo_id=dev_b1, zona_id=sala_b,
        timestamp=ts(dt_lectura),
        metrica="hr_pct", valor=hr, unidad="%", flag_qc="ok"
    )
    insert("lectura_ambiental",
        dispositivo_id=dev_b1, zona_id=sala_b,
        timestamp=ts(dt_lectura),
        metrica="vpd_kpa", valor=vpd, unidad="kPa",
        flag_qc="ok" if 0.8 <= vpd <= 1.4 else "sospechoso"
    )

for i in range(100):
    dt_lectura = base_ts + timedelta(hours=i * 2.4)
    hora = dt_lectura.hour
    co2 = round(random.gauss(850 if 6 <= hora < 22 else 1100, 80), 0)
    insert("lectura_ambiental",
        dispositivo_id=dev_b2, zona_id=sala_b,
        timestamp=ts(dt_lectura),
        metrica="co2_ppm", valor=co2, unidad="ppm",
        flag_qc="ok" if co2 < 1500 else "sospechoso"
    )

# ══════════════════════════════════════════════════════════════════════════════
# 12. GENÓMICA — PANEL, PERFILES, COMPARACIONES
# ══════════════════════════════════════════════════════════════════════════════

panel_id = uid()
insert("panel_marcadores",
    id=panel_id,
    nombre="CannSNP-48 v1",
    version="1.0",
    cantidad_marcadores=48,
    tecnologia="snp_array",
    descripcion="Panel de 48 SNPs informativos para identificación de cultivar e inferencia de quimiotipo en C. sativa."
)

# Generar alelos ficticios pero consistentes por cultivar
def generar_perfil(n=48, error_rate=0.0):
    bases = ["A", "T", "C", "G"]
    perfil = {}
    for i in range(1, n+1):
        if random.random() < error_rate:
            alelo = random.choice(bases) + "/" + random.choice(bases)
        else:
            a1 = random.choice(bases)
            a2 = random.choice([a1, random.choice(bases)])
            alelo = f"{a1}/{a2}"
        perfil[f"SNP_{i:03d}"] = alelo
    return perfil

random.seed(10)
perfil_ref_cbd = generar_perfil(48)
perfil_ref_nk  = generar_perfil(48)

# Perfil de referencia de cada cultivar (es_referencia=1)
pm_ref_cbd = uid(); pm_ref_nk = uid()
insert("perfil_marcadores",
    id=pm_ref_cbd, muestra_id=m_gen_cbd, panel_id=panel_id,
    fecha_generacion=fecha(date(2024, 11, 5)),
    es_referencia=1,
    datos_perfil=js(perfil_ref_cbd),
    notas="Perfil de referencia Pampa CBD — generado de planta madre PM-PCBD-001"
)
insert("perfil_marcadores",
    id=pm_ref_nk, muestra_id=m_gen_nk, panel_id=panel_id,
    fecha_generacion=fecha(date(2024, 11, 7)),
    es_referencia=1,
    datos_perfil=js(perfil_ref_nk),
    notas="Perfil de referencia Norte Kush — generado de madre NK original"
)

# Perfiles de muestras de flor (variación mínima, confirman identidad)
def perfil_con_variacion(base, error_rate=0.04):
    p = dict(base)
    bases = ["A", "T", "C", "G"]
    for k in random.sample(list(p.keys()), int(len(p) * error_rate)):
        p[k] = random.choice(bases) + "/" + random.choice(bases)
    return p

pm_flor_cbd = uid(); pm_flor_nk = uid()
insert("perfil_marcadores",
    id=pm_flor_cbd, muestra_id=m_cbd_flor1, panel_id=panel_id,
    fecha_generacion=fecha(date(2025, 2, 25)),
    es_referencia=0,
    datos_perfil=js(perfil_con_variacion(perfil_ref_cbd, 0.04))
)
insert("perfil_marcadores",
    id=pm_flor_nk, muestra_id=m_nk_flor1, panel_id=panel_id,
    fecha_generacion=fecha(date(2025, 2, 27)),
    es_referencia=0,
    datos_perfil=js(perfil_con_variacion(perfil_ref_nk, 0.04))
)

# Comparaciones de identidad
def calcular_similitud(p1, p2):
    coincidencias = sum(1 for k in p1 if p1.get(k) == p2.get(k))
    return round(coincidencias / len(p1), 4)

sim_cbd = calcular_similitud(
    json.loads(cur.execute("SELECT datos_perfil FROM perfil_marcadores WHERE id=?", (pm_flor_cbd,)).fetchone()[0]),
    json.loads(cur.execute("SELECT datos_perfil FROM perfil_marcadores WHERE id=?", (pm_ref_cbd,)).fetchone()[0])
)
sim_nk = calcular_similitud(
    json.loads(cur.execute("SELECT datos_perfil FROM perfil_marcadores WHERE id=?", (pm_flor_nk,)).fetchone()[0]),
    json.loads(cur.execute("SELECT datos_perfil FROM perfil_marcadores WHERE id=?", (pm_ref_nk,)).fetchone()[0])
)

insert("comparacion_identidad",
    id=uid(),
    perfil_consulta_id=pm_flor_cbd, perfil_referencia_id=pm_ref_cbd,
    puntaje_similitud=sim_cbd,
    coincidencia=1 if sim_cbd >= 0.90 else 0,
    metodo="matching_alélico_directo",
    fecha_ejecucion=fecha(date(2025, 3, 1)),
    notas=f"Similitud {sim_cbd:.1%} — identidad confirmada"
)
insert("comparacion_identidad",
    id=uid(),
    perfil_consulta_id=pm_flor_nk, perfil_referencia_id=pm_ref_nk,
    puntaje_similitud=sim_nk,
    coincidencia=1 if sim_nk >= 0.90 else 0,
    metodo="matching_alélico_directo",
    fecha_ejecucion=fecha(date(2025, 3, 1)),
    notas=f"Similitud {sim_nk:.1%} — identidad confirmada"
)

# ══════════════════════════════════════════════════════════════════════════════
# COMMIT Y RESUMEN
# ══════════════════════════════════════════════════════════════════════════════

conn.commit()

print("Base de datos poblada correctamente.\n")
tablas = [
    "usuario", "organizacion", "sitio", "zona",
    "cultivar", "alias_cultivar", "quimiotipo_cultivar", "fuente_propagacion",
    "planta", "ciclo_cultivo", "lote_cultivo", "lote_cultivo_planta", "lote_cosecha",
    "muestra", "resultado_laboratorio", "item_resultado_laboratorio",
    "dispositivo_sensor", "lectura_ambiental", "evento_tratamiento",
    "panel_marcadores", "perfil_marcadores", "comparacion_identidad",
    "membresia_organizacion"
]
for tabla in tablas:
    count = cur.execute(f"SELECT COUNT(*) FROM {tabla}").fetchone()[0]
    print(f"  {tabla:<35} {count:>4} filas")

conn.close()
