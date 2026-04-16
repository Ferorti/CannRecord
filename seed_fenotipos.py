"""
Script de seed: fenotipos y trazabilidad regulatoria.
Requiere que ya se hayan corrido todos los scripts anteriores.

Carga observaciones fenotípicas para plantas de Canndico (C1-QCBD, ciclo Q4-2024)
e hitos regulatorios para los ciclos de Canndico en INTA Oliveros.

Uso:
    python seed_fenotipos.py
    python seed_fenotipos.py /ruta/a/cannabis_demo.db
"""

import sqlite3
import uuid
import sys
import random
from datetime import date, timedelta

DB_PATH = sys.argv[1] if len(sys.argv) > 1 else "../cannabis_demo.db"
SCHEMA_PATH = sys.argv[2] if len(sys.argv) > 2 else "schema_fenotipos_regulatorio.sql"

random.seed(55)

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
print("Schema fenotipos y regulatorio aplicado.")

# ── Obtener referencias ───────────────────────────────────────────────────────

u_campo = cur.execute(
    "SELECT id FROM usuario WHERE email = 'campo@canndico.net'"
).fetchone()["id"]

# Plantas cosechadas de Canndico ciclo A — las que tienen datos completos
plantas_can_a = cur.execute("""
    SELECT p.id, p.codigo_tag, c.nombre_canonico as variedad,
           lc.id as lote_id, lc.nombre as lote_nombre
    FROM planta p
    JOIN fuente_propagacion fp ON fp.id = p.fuente_propagacion_id
    JOIN cultivar c ON c.id = fp.cultivar_id
    JOIN lote_cultivo_planta lcp ON lcp.planta_id = p.id
    JOIN lote_cultivo lc ON lc.id = lcp.lote_cultivo_id
    JOIN ciclo_cultivo cc ON cc.id = lc.ciclo_cultivo_id
    JOIN sitio s ON s.id = cc.sitio_id
    JOIN organizacion o ON o.id = s.org_id
    WHERE o.nombre = 'Canndico SRL'
    AND p.estado = 'cosechada'
    ORDER BY p.codigo_tag
""").fetchall()

ciclos_canndico = cur.execute("""
    SELECT cc.id, cc.nombre, cc.fecha_inicio, cc.fecha_fin
    FROM ciclo_cultivo cc
    JOIN sitio s ON s.id = cc.sitio_id
    JOIN organizacion o ON o.id = s.org_id
    WHERE o.nombre = 'Canndico SRL'
    ORDER BY cc.fecha_inicio
""").fetchall()

lotes_canndico = cur.execute("""
    SELECT lc.id, lc.nombre, lc.fecha_cosecha_real, cc.id as ciclo_id
    FROM lote_cultivo lc
    JOIN ciclo_cultivo cc ON cc.id = lc.ciclo_cultivo_id
    JOIN sitio s ON s.id = cc.sitio_id
    JOIN organizacion o ON o.id = s.org_id
    WHERE o.nombre = 'Canndico SRL'
    AND lc.fecha_cosecha_real IS NOT NULL
    ORDER BY lc.nombre
""").fetchall()

# ── Observaciones fenotípicas ─────────────────────────────────────────────────
# Tres momentos: vegetativo, floración, cosecha
# Rasgos basados en literatura: Salentijn et al. 2020 (Frontiers Plant Science)
# y Backer et al. 2024 (Scientific Reports GWAS drug-type cannabis)

def insertar_observacion(planta_id, lote_id, fecha_obs, etapa, categoria, rasgo,
                          valor_num=None, valor_cat=None, unidad=None, notas=None):
    cur.execute("""
        INSERT INTO observacion_fenotipica (
            id, planta_id, lote_cultivo_id, fecha_observacion,
            etapa_fenologica, categoria, rasgo,
            valor_numerico, valor_categorico, unidad,
            observador_id, notas
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (uid(), planta_id, lote_id, fecha(fecha_obs), etapa, categoria,
          rasgo, valor_num, valor_cat, unidad, u_campo, notas))

# Rangos realistas por variedad basados en literatura
rangos_variedad = {
    "C1-QCBD": {
        "altura_cm":       (90,  130),   # tipo III outdoor, altura moderada
        "diametro_tallo_mm": (12, 18),
        "entrenudo_cm":    (8,   14),
        "rendimiento_gr":  (450, 650),   # bibliografía: 600 gr/planta exterior
        "dias_floracion":  (63,  70),
    },
    "Original Amnesia": {
        "altura_cm":       (150, 210),   # sativa, alta
        "diametro_tallo_mm": (14, 22),
        "entrenudo_cm":    (12,  20),
        "rendimiento_gr":  (500, 750),
        "dias_floracion":  (70,  80),
    },
    "Deep Mandarine": {
        "altura_cm":       (100, 150),
        "diametro_tallo_mm": (12, 18),
        "entrenudo_cm":    (8,   14),
        "rendimiento_gr":  (400, 600),
        "dias_floracion":  (56,  63),
    },
    "Jagg Kush": {
        "altura_cm":       (80,  120),   # índica, compacta
        "diametro_tallo_mm": (10, 16),
        "entrenudo_cm":    (5,   10),
        "rendimiento_gr":  (280, 420),   # 380 gr/m2 del descriptor
        "dias_floracion":  (56,  63),
    },
}

for planta in plantas_can_a:
    pid = planta["id"]
    lote_id = planta["lote_id"]
    variedad = planta["variedad"]
    r = rangos_variedad.get(variedad, rangos_variedad["C1-QCBD"])

    # Fecha base de plantación — aproximar desde código tag
    f_base = date(2024, 9, 1)

    # ── Observación 1: vegetativo (semana 3) ──────────────────
    f_veg = f_base + timedelta(days=21)

    insertar_observacion(pid, lote_id, f_veg, "vegetativo", "morfologica",
        "altura_planta_cm",
        valor_num=round(random.uniform(25, 45), 1), unidad="cm")

    insertar_observacion(pid, lote_id, f_veg, "vegetativo", "morfologica",
        "arquitectura_planta",
        valor_cat=random.choice(["erecta", "erecta", "intermedia"]))

    insertar_observacion(pid, lote_id, f_veg, "vegetativo", "sanitaria",
        "presencia_plagas",
        valor_cat=random.choice(["no", "no", "no", "leve"]))

    insertar_observacion(pid, lote_id, f_veg, "vegetativo", "sanitaria",
        "estado_general",
        valor_num=random.choice([4, 4, 5, 5]), unidad="escala_1_5")

    # ── Observación 2: floración (semana 7) ───────────────────
    dias_flor = random.randint(*r["dias_floracion"])
    f_flor = f_base + timedelta(days=dias_flor)

    altura_final = round(random.uniform(*r["altura_cm"]), 1)
    insertar_observacion(pid, lote_id, f_flor, "floracion", "morfologica",
        "altura_planta_cm", valor_num=altura_final, unidad="cm")

    insertar_observacion(pid, lote_id, f_flor, "floracion", "morfologica",
        "diametro_tallo_mm",
        valor_num=round(random.uniform(*r["diametro_tallo_mm"]), 1), unidad="mm")

    insertar_observacion(pid, lote_id, f_flor, "floracion", "morfologica",
        "longitud_entrenudo_cm",
        valor_num=round(random.uniform(*r["entrenudo_cm"]), 1), unidad="cm")

    insertar_observacion(pid, lote_id, f_flor, "floracion", "morfologica",
        "densidad_ramificacion",
        valor_cat=random.choice(["media", "media", "alta"]))

    insertar_observacion(pid, lote_id, f_flor, "floracion", "fenologica",
        "dias_inicio_floracion",
        valor_num=dias_flor, unidad="dias")

    insertar_observacion(pid, lote_id, f_flor, "floracion", "productiva",
        "densidad_flores",
        valor_cat=random.choice(["media", "alta", "alta"]))

    insertar_observacion(pid, lote_id, f_flor, "floracion", "productiva",
        "densidad_tricomas",
        valor_cat=random.choice(["media", "alta", "alta"]))

    insertar_observacion(pid, lote_id, f_flor, "floracion", "sanitaria",
        "presencia_hongos",
        valor_cat=random.choice(["no", "no", "no", "leve"]))

    # ── Observación 3: cosecha ────────────────────────────────
    f_cosecha = f_base + timedelta(days=dias_flor + random.randint(35, 50))

    insertar_observacion(pid, lote_id, f_cosecha, "cosecha", "productiva",
        "rendimiento_gr_planta",
        valor_num=round(random.uniform(*r["rendimiento_gr"]), 1), unidad="gr")

    insertar_observacion(pid, lote_id, f_cosecha, "cosecha", "fenologica",
        "semanas_floracion",
        valor_num=round(random.uniform(8, 11), 1), unidad="semanas")

    insertar_observacion(pid, lote_id, f_cosecha, "cosecha", "sanitaria",
        "estado_general",
        valor_num=random.choice([3, 4, 4, 5]), unidad="escala_1_5")

print(f"Observaciones fenotípicas cargadas: {len(plantas_can_a)} plantas × ~13 rasgos × 3 momentos")

# ── Hitos regulatorios ────────────────────────────────────────────────────────
# Marco: Ley 27350, Decreto 883/2020, resoluciones SENASA/INASE
# Hitos por ciclo y por lote de cosecha

hitos_ciclo_a = [
    # (ciclo_idx, lote_idx, tipo, fecha, organismo, expediente, resultado, descripcion)
    (0, None, "registro_variedad",         date(2024, 6, 15), "INASE",
     "EXP-INASE-2024-0412", "aprobado",
     "Registro de variedades C1-QCBD, Original Amnesia, Deep Mandarine y Jagg Kush "
     "para uso en investigación y producción de cannabis medicinal."),

    (0, None, "autorizacion_cultivo",      date(2024, 8, 1),  "SENASA",
     "EXP-SENASA-2024-1823", "aprobado",
     "Autorización de cultivo outdoor en establecimiento INTA Oliveros. "
     "Superficie autorizada: 3.800 m2. Ciclo Q4-2024."),

    (0, None, "inspeccion_establecimiento", date(2024, 9, 5), "SENASA",
     "INSP-SENASA-2024-0091", "aprobado",
     "Inspección previa al inicio del ciclo. "
     "Verificación de infraestructura de seguridad y protocolos de trazabilidad."),

    (0, None, "muestreo_oficial",           date(2025, 1, 5), "SENASA",
     "MUE-SENASA-2025-0014", "aprobado",
     "Muestreo oficial pre-cosecha. Toma de muestras representativas "
     "de los cuatro lotes para análisis de THC."),

    (0, None, "resultado_analitico_thc",    date(2025, 1, 12), "SENASA",
     "RES-SENASA-2025-0014", "aprobado",
     "Resultados analíticos THC dentro de los límites normativos. "
     "C1-QCBD: 0.19% THC. Original Amnesia: 22.4% THC (uso medicinal autorizado). "
     "Deep Mandarine: 7.8% THC. Jagg Kush: 18.6% THC."),
]

hitos_por_lote = [
    ("Lote C1-QCBD — Q4 2024",
     date(2025, 1, 14), "SENASA", "AUT-COS-2025-0031", "aprobado",
     "Autorización de cosecha Lote C1-QCBD. THC verificado dentro de norma."),

    ("Lote Original Amnesia — Q4 2024",
     date(2025, 1, 17), "SENASA", "AUT-COS-2025-0032", "aprobado",
     "Autorización de cosecha Lote Original Amnesia. "
     "Uso medicinal bajo protocolo de trazabilidad SENASA."),

    ("Lote Deep Mandarine — Q4 2024",
     date(2025, 1, 19), "SENASA", "AUT-COS-2025-0033", "aprobado",
     "Autorización de cosecha Lote Deep Mandarine."),

    ("Lote Jagg Kush — Q4 2024",
     date(2025, 1, 23), "SENASA", "AUT-COS-2025-0034", "aprobado",
     "Autorización de cosecha Lote Jagg Kush."),
]

# Insertar hitos de ciclo
ciclo_a_id = ciclos_canndico[0]["id"]
ciclo_b_id = ciclos_canndico[1]["id"]

for _, lote_idx, tipo, f, org, exp, res, desc in hitos_ciclo_a:
    cur.execute("""
        INSERT INTO hito_regulatorio (
            id, ciclo_cultivo_id, tipo_hito, fecha_hito,
            organismo, numero_expediente, resultado, descripcion
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (uid(), ciclo_a_id, tipo, fecha(f), org, exp, res, desc))

# Insertar hitos de autorización de cosecha por lote
for nombre_lote, f, org, exp, res, desc in hitos_por_lote:
    lote = next((l for l in lotes_canndico if l["nombre"] == nombre_lote), None)
    if lote:
        cur.execute("""
            INSERT INTO hito_regulatorio (
                id, ciclo_cultivo_id, lote_cultivo_id, tipo_hito,
                fecha_hito, organismo, numero_expediente, resultado, descripcion
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (uid(), ciclo_a_id, lote["id"], "autorizacion_cosecha",
              fecha(f), org, exp, res, desc))

# Disposición de producto para lotes cosechados
for lote in lotes_canndico:
    f_disp = date.fromisoformat(lote["fecha_cosecha_real"]) + timedelta(days=30)
    cur.execute("""
        INSERT INTO hito_regulatorio (
            id, ciclo_cultivo_id, lote_cultivo_id, tipo_hito,
            fecha_hito, organismo, resultado, descripcion
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (uid(), ciclo_a_id, lote["id"], "disposicion_producto",
          fecha(f_disp), "SENASA", "aprobado",
          f"Declaración de disposición de producto — {lote['nombre']}. "
          "Material destinado a investigación y elaboración de productos medicinales "
          "bajo protocolo ANMAT."))

# Hitos del ciclo B (en curso)
cur.execute("""
    INSERT INTO hito_regulatorio (
        id, ciclo_cultivo_id, tipo_hito, fecha_hito,
        organismo, numero_expediente, resultado, descripcion
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
""", (uid(), ciclo_b_id, "autorizacion_cultivo", fecha(date(2025, 2, 20)),
      "SENASA", "EXP-SENASA-2025-0441", "aprobado",
      "Autorización ciclo Q1/Q2 2025. Mismas variedades, mismo establecimiento."))

cur.execute("""
    INSERT INTO hito_regulatorio (
        id, ciclo_cultivo_id, tipo_hito, fecha_hito,
        organismo, numero_expediente, resultado, descripcion
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
""", (uid(), ciclo_b_id, "inspeccion_establecimiento", fecha(date(2025, 3, 10)),
      "SENASA", "INSP-SENASA-2025-0028", "aprobado",
      "Inspección previa ciclo Q1/Q2 2025. Sin observaciones."))

conn.commit()

# ── Resumen ───────────────────────────────────────────────────────────────────

print("\nFenotipos y regulatorio cargados.\n")
for tabla in ["observacion_fenotipica", "hito_regulatorio"]:
    count = cur.execute(f"SELECT COUNT(*) FROM {tabla}").fetchone()[0]
    print(f"  {tabla:<35} {count:>4} filas")

conn.close()
