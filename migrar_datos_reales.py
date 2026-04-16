"""
Script de migración: agrega datos reales de Canndico/INTA a la base existente.
No modifica ni elimina datos fake de BioSeed.

Uso:
    python migrar_datos_reales.py
    python migrar_datos_reales.py /ruta/a/cannabis_demo.db
"""

import sqlite3
import json
import uuid
import sys

DB_PATH = sys.argv[1] if len(sys.argv) > 1 else "../cannabis_demo.db"

def uid():
    return str(uuid.uuid4())

def js(obj):
    return json.dumps(obj, ensure_ascii=False)

conn = sqlite3.connect(DB_PATH)
conn.execute("PRAGMA foreign_keys = ON")
cur = conn.cursor()

# ── 1. Agregar columna extra a cultivar si no existe ──────────────────────────

try:
    cur.execute("ALTER TABLE cultivar ADD COLUMN extra TEXT")
    conn.commit()
    print("Columna 'extra' agregada a tabla cultivar.")
except sqlite3.OperationalError:
    print("Columna 'extra' ya existe — omitiendo.")

# ── 2. Organizaciones ─────────────────────────────────────────────────────────

org_canndico = uid()
org_kannapedia   = uid()

cur.execute("""
    INSERT INTO organizacion (id, nombre, pais, region, plan)
    VALUES (?, ?, ?, ?, ?)
""", (org_canndico, "Canndico SRL", "Argentina", "Santa Fe", "profesional"))

cur.execute("""
    INSERT INTO organizacion (id, nombre, pais, region, plan)
    VALUES (?, ?, ?, ?, ?)
""", (org_kannapedia, "Kannapedia", "Argentina", "Buenos Aires", "profesional"))

# ── 3. Sitios ─────────────────────────────────────────────────────────────────

sitio_inta = uid()
cur.execute("""
    INSERT INTO sitio (id, org_id, nombre, tipo, direccion, latitud, longitud)
    VALUES (?, ?, ?, ?, ?, ?, ?)
""", (
    sitio_inta, org_canndico,
    "Estación Experimental Agropecuaria INTA Oliveros",
    "outdoor",
    "Ruta Nacional 11 km 353, Oliveros, Santa Fe",
    -32.5619972, -60.8563279
))

sitio_pergamino = uid()
cur.execute("""
    INSERT INTO sitio (id, org_id, nombre, tipo, direccion, latitud, longitud)
    VALUES (?, ?, ?, ?, ?, ?, ?)
""", (
    sitio_pergamino, org_kannapedia,
    "Parque Industrial Independencia — Pergamino",
    "outdoor",
    "Ruta Provincial 32 km 18, Pergamino, Buenos Aires",
    -33.9035195, -60.7035592
))

# ── 4. Variedades (tabla llamada cultivar en el schema actual) ────────────────

variedades = [
    {
        "id": uid(),
        "org_id": org_canndico,
        "nombre_canonico": "C1-QCBD",
        "nombre_criador": "Canndico SRL",
        "notas": "Cepa rica en CBD con bajo contenido de THC. Alta tolerancia a climas templados.",
        "extra": js({
            "descripcion": "Queen CBD es una cepa rica en CBD, con un bajo contenido de THC, lo que la hace ideal para quienes buscan los beneficios terapéuticos del cannabis sin efectos psicoactivos significativos.",
            "dominancia": "indica 80% sativa 20%",
            "deriva": "Banana Split de DNA x Medical Seeds x Swiss Dream CBD",
            "efecto": "relajante, cero efectos psicoactivos",
            "aroma": ["Aromas frutales", "Florales", "Terrosos"],
            "floracion_dias": 63,
            "rendimiento": "Alto, especialmente en climas templados",
            "usos_terapeuticos": ["Alivio del dolor", "Reducción de la ansiedad", "Propiedades antiinflamatorias"],
            "uso_medicinal": ["Dolor crónico", "Epilepsia", "Ansiedad"],
            "anotaciones": ["Resistente a plagas", "Resistente a altas temperaturas"],
            "siembra": "Prefiere climas templados con luz solar directa, aunque puede adaptarse a climas más fríos.",
            "recoleccion": "Florece en 8-10 semanas, recolectar cuando los tricomas estén lechosos."
        }),
        "quimiotipos": [
            {"quimiotipo": "tipo_iii", "thc_pct_min": 0.1, "thc_pct_max": 0.5,
             "cbd_pct_min": 10.0, "cbd_pct_max": 18.0, "notas": "Fenotipo dominante"}
        ],
        "aliases": [
            {"alias": "Queen CBD", "fuente": "mercado"},
            {"alias": "C1-QCBD",  "fuente": "regulatorio"}
        ]
    },
    {
        "id": uid(),
        "org_id": org_canndico,
        "nombre_canonico": "Deep Mandarine",
        "nombre_criador": "Canndico SRL",
        "notas": "CBD alto con perfil aromático cítrico. Requiere buena ventilación por su densidad.",
        "extra": js({
            "descripcion": "Deep Mandarine es una cepa rica en CBD con un perfil aromático cítrico, ideal para quienes buscan una experiencia terapéutica sin un 'subidón' fuerte.",
            "dominancia": "indica predominante",
            "efecto": "relajante, bienestar sin efectos psicoactivos intensos",
            "aroma": ["Cítrico", "Frutal", "Fresco"],
            "floracion_dias": 60,
            "rendimiento": "670 gr/m2",
            "usos_terapeuticos": ["Alivio del estrés", "Reducción de la ansiedad", "Relajación general"],
            "uso_medicinal": ["Estrés", "Ansiedad", "Dolor"],
            "anotaciones": ["Requiere buena ventilación", "Control de humedad"],
            "siembra": "Crece bien en climas cálidos, requiere buena ventilación y control de humedad.",
            "recoleccion": "Florece en 8-9 semanas, recolectar cuando los tricomas tengan un tinte ámbar."
        }),
        "quimiotipos": [
            {"quimiotipo": "tipo_ii", "thc_pct_min": 5.0, "thc_pct_max": 10.0,
             "cbd_pct_min": 10.0, "cbd_pct_max": 16.0, "notas": "CBD alto, THC moderado según fenotipo"}
        ],
        "aliases": [
            {"alias": "Deep Mandarine", "fuente": "mercado"}
        ]
    },
    {
        "id": uid(),
        "org_id": org_canndico,
        "nombre_canonico": "Original Amnesia",
        "nombre_criador": "Canndico SRL",
        "notas": "Sativa de alto THC. Efectos energizantes y estimulantes. Muy alto rendimiento en interior.",
        "extra": js({
            "descripcion": "Original Amnesia es una cepa sativa con alto contenido de THC, conocida por sus efectos energizantes y estimulantes.",
            "dominancia": "sativa predominante",
            "efecto": "energizante, eufórico, estimulante mental",
            "aroma": ["Cítrico", "Incienso", "Especiado"],
            "floracion_dias": 70,
            "rendimiento": "Muy alto en interiores con técnicas de entrenamiento",
            "usos_terapeuticos": ["Energizante", "Euforia", "Estimulante mental"],
            "uso_medicinal": ["Fatiga", "Depresión", "Estrés"],
            "anotaciones": ["Responde bien a SCROG", "Prefiere climas cálidos"],
            "siembra": "Prefiere climas cálidos y soleados, responde bien a técnicas de entrenamiento como SCROG.",
            "recoleccion": "Florece en 9-10 semanas, recolectar cuando los tricomas estén completamente lechosos."
        }),
        "quimiotipos": [
            {"quimiotipo": "tipo_i", "thc_pct_min": 18.0, "thc_pct_max": 24.0,
             "cbd_pct_min": 0.05, "cbd_pct_max": 0.3, "notas": "THC alto, CBD bajo"}
        ],
        "aliases": [
            {"alias": "Original Amnesia", "fuente": "mercado"}
        ]
    },
    {
        "id": uid(),
        "org_id": org_canndico,
        "nombre_canonico": "Purple Kush",
        "nombre_criador": "Canndico SRL",
        "notas": "Índica pura de alto THC. Efectos sedantes y relajantes profundos.",
        "extra": js({
            "descripcion": "Purple Kush es una cepa índica pura, conocida por su alto contenido de THC y sus efectos profundamente relajantes y sedantes.",
            "dominancia": "indica pura",
            "efecto": "relajación profunda, sedación, alivio del dolor",
            "aroma": ["Dulce", "Terroso", "Frutal"],
            "floracion_dias": 60,
            "rendimiento": "Moderado, alta resistencia a plagas y enfermedades",
            "usos_terapeuticos": ["Relajación profunda", "Sedación", "Alivio del dolor"],
            "uso_medicinal": ["Insomnio", "Dolor crónico", "Estrés"],
            "anotaciones": ["Altamente resistente a plagas", "Prefiere climas fríos y secos"],
            "siembra": "Prefiere climas más fríos y secos, especialmente en exteriores.",
            "recoleccion": "Florece en 8-9 semanas, recolectar cuando las flores adquieran un tono púrpura oscuro."
        }),
        "quimiotipos": [
            {"quimiotipo": "tipo_i", "thc_pct_min": 18.0, "thc_pct_max": 22.0,
             "cbd_pct_min": 0.05, "cbd_pct_max": 0.5, "notas": "THC alto, CBD bajo"}
        ],
        "aliases": [
            {"alias": "Purple Kush", "fuente": "mercado"}
        ]
    },
    {
        "id": uid(),
        "org_id": org_kannapedia,
        "nombre_canonico": "Aromito",
        "nombre_criador": "Kannapedia",
        "notas": "Variedad adaptada al clima del litoral argentino. Alta tolerancia a temperaturas elevadas.",
        "extra": js({
            "descripcion": "Alto contenido de CBD con una estructura fuerte y un gran desarrollo de terpenos, otorgándole un gusto cítrico con notas sabor a mandarina.",
            "dominancia": "indica 80% sativa 20%",
            "deriva": "Banana Split de DNA x Medical Seeds x Swiss Dream CBD",
            "efecto": "relajante, cero efectos psicoactivos",
            "aroma": ["Jengibre", "Cítrico con notas de diesel"],
            "floracion_dias": 70,
            "rendimiento": "600 gr/planta en exterior",
            "usos_terapeuticos": ["Alivio del dolor", "Reducción de la ansiedad", "Propiedades antiinflamatorias"],
            "uso_medicinal": ["Dolor crónico", "Epilepsia", "Ansiedad"],
            "anotaciones": ["Resistente a plagas", "Resistente a altas temperaturas", "Adaptada al clima del litoral"],
            "siembra": "Prefiere climas templados con luz solar directa, aunque puede adaptarse a climas más fríos.",
            "recoleccion": "Florece en 8-10 semanas, recolectar cuando los tricomas estén lechosos."
        }),
        "quimiotipos": [
            {"quimiotipo": "tipo_iii", "thc_pct_min": 0.1, "thc_pct_max": 0.3,
             "cbd_pct_min": 10.0, "cbd_pct_max": 16.0, "notas": "CBD alto, THC bajo. Uso medicinal."}
        ],
        "aliases": [
            {"alias": "Aromito", "fuente": "mercado"}
        ]
    },
    {
        "id": uid(),
        "org_id": org_canndico,
        "nombre_canonico": "Jagg Kush",
        "nombre_criador": "Kannapedia",  # criador original, cultivada por Canndico
        "notas": "Índica de rendimiento medio, olor característico.",
        "extra": js({
            "descripcion": "Cepa índica de rendimiento medio con olor característico.",
            "aroma": ["Terroso", "Especiado"],
            "rendimiento": "380 gr/m2",
            "usos_terapeuticos": ["Relajación", "Alivio del dolor"],
        }),
        "quimiotipos": [
            {"quimiotipo": "tipo_i", "thc_pct_min": 16.0, "thc_pct_max": 20.0,
             "cbd_pct_min": 0.1, "cbd_pct_max": 0.5, "notas": "THC moderado-alto"}
        ],
        "aliases": [
            {"alias": "Jagg Kush", "fuente": "mercado"}
        ]
    },
]

# ── 5. Insertar variedades, quimiotipos y aliases ─────────────────────────────

for v in variedades:
    cur.execute("""
        INSERT INTO cultivar (id, org_id, nombre_canonico, nombre_criador, notas, extra)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (v["id"], v["org_id"], v["nombre_canonico"], v["nombre_criador"], v["notas"], v["extra"]))

    for q in v["quimiotipos"]:
        cur.execute("""
            INSERT INTO quimiotipo_cultivar
                (id, cultivar_id, quimiotipo, thc_pct_min, thc_pct_max, cbd_pct_min, cbd_pct_max, notas)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (uid(), v["id"], q["quimiotipo"], q["thc_pct_min"], q["thc_pct_max"],
              q["cbd_pct_min"], q["cbd_pct_max"], q.get("notas")))

    for a in v["aliases"]:
        cur.execute("""
            INSERT INTO alias_cultivar (id, cultivar_id, alias, fuente)
            VALUES (?, ?, ?, ?)
        """, (uid(), v["id"], a["alias"], a["fuente"]))

conn.commit()

# ── Resumen ───────────────────────────────────────────────────────────────────

print("\nMigración completada.\n")
for tabla in ["organizacion", "sitio", "cultivar", "quimiotipo_cultivar", "alias_cultivar"]:
    count = cur.execute(f"SELECT COUNT(*) FROM {tabla}").fetchone()[0]
    print(f"  {tabla:<30} {count:>4} filas totales")

conn.close()
