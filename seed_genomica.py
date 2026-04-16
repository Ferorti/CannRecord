"""
Script de seed: datos genómicos del informe SAR1053 (Canndico BioData Analytics).
Requiere que ya se hayan corrido seed_data.py, migrar_datos_reales.py y seed_canndico.py.

Vincula el análisis a la planta CAN-C1-A-001 (C1-QCBD, INTA Oliveros) como
aproximación — el análisis original es de 2022, esta planta es de 2024.

Uso:
    python seed_genomica.py
    python seed_genomica.py /ruta/a/cannabis_demo.db
"""

import sqlite3
import uuid
import sys

DB_PATH = sys.argv[1] if len(sys.argv) > 1 else "../cannabis_demo.db"
SCHEMA_PATH = sys.argv[2] if len(sys.argv) > 2 else "schema_genomico.sql"

def uid():
    return str(uuid.uuid4())

conn = sqlite3.connect(DB_PATH)
conn.execute("PRAGMA foreign_keys = ON")
conn.row_factory = sqlite3.Row
cur = conn.cursor()

# ── Aplicar schema genómico ───────────────────────────────────────────────────

with open(SCHEMA_PATH) as f:
    conn.executescript(f.read())
print("Schema genómico aplicado.")

# ── Obtener muestra de referencia ─────────────────────────────────────────────
# Usar la muestra de hoja GEN-PCBD-001 que ya existe y está vinculada a
# una planta de C1-QCBD. Si no existe, buscar cualquier muestra de C1-QCBD.

muestra = cur.execute("""
    SELECT m.id, m.codigo_laboratorio, p.codigo_tag
    FROM muestra m
    JOIN planta p ON p.id = m.planta_id
    JOIN fuente_propagacion fp ON fp.id = p.fuente_propagacion_id
    JOIN cultivar c ON c.id = fp.cultivar_id
    WHERE c.nombre_canonico = 'C1-QCBD'
    AND p.codigo_tag = 'CAN-C1-A-001'
    LIMIT 1
""").fetchone()

if not muestra:
    # Fallback: cualquier muestra de C1-QCBD
    muestra = cur.execute("""
        SELECT m.id, m.codigo_laboratorio, p.codigo_tag
        FROM muestra m
        JOIN planta p ON p.id = m.planta_id
        JOIN fuente_propagacion fp ON fp.id = p.fuente_propagacion_id
        JOIN cultivar c ON c.id = fp.cultivar_id
        WHERE c.nombre_canonico = 'C1-QCBD'
        LIMIT 1
    """).fetchone()

if not muestra:
    # Crear muestra nueva para CAN-C1-A-001
    planta = cur.execute("""
        SELECT p.id FROM planta p
        JOIN fuente_propagacion fp ON fp.id = p.fuente_propagacion_id
        JOIN cultivar c ON c.id = fp.cultivar_id
        WHERE c.nombre_canonico = 'C1-QCBD'
        AND p.codigo_tag = 'CAN-C1-A-001'
    """).fetchone()

    u_tecnico = cur.execute(
        "SELECT id FROM usuario WHERE email = 'lab@bioseed.ar'"
    ).fetchone()["id"]

    muestra_id = uid()
    cur.execute("""
        INSERT INTO muestra (id, planta_id, tipo_tejido, fecha_recoleccion,
            usuario_recolector_id, codigo_laboratorio, estado)
        VALUES (?, ?, 'hoja', '2024-10-20', ?, 'SAR1053-GEN', 'analizada')
    """, (muestra_id, planta["id"], u_tecnico))
    muestra_id_final = muestra_id
    print(f"Muestra creada: SAR1053-GEN → planta CAN-C1-A-001")
else:
    muestra_id_final = muestra["id"]
    print(f"Usando muestra existente: {muestra['codigo_laboratorio']} → planta {muestra['codigo_tag']}")

# ── 1. Análisis genómico principal ────────────────────────────────────────────

ag_id = uid()
cur.execute("""
    INSERT INTO analisis_genomico (
        id, muestra_id, genoma_referencia, secuenciador, tipo_analisis,
        fecha_analisis, bases_secuenciadas, cobertura_promedio, cobertura_mediana,
        genes_analizados, genes_sin_cobertura, genes_cobertura_baja,
        contenido_gc_pct, notas
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
""", (
    ag_id,
    muestra_id_final,
    "Jamaican Lion Mother GCA_012923435.1",
    "Illumina MiSeq",
    "wgs",
    "2023-02-07",
    47585522,       # 47.585.522 pb
    20.2,
    22.03,
    26927,          # 26.927 genes analizados
    143,            # genes sin cobertura
    333,            # genes cobertura < 1x
    38.0,
    "Análisis WGS muestra SAR1053 (C1-QCBD, INTA Oliveros). "
    "Referencia: Canndico BioData Analytics, febrero 2023."
))

# ── 2. Determinación de sexo ──────────────────────────────────────────────────

cur.execute("""
    INSERT INTO resultado_sexo (id, analisis_id, y_ratio, sexo_inferido, notas)
    VALUES (?, ?, ?, ?, ?)
""", (
    uid(), ag_id,
    0.022,          # Y-Ratio del informe
    "femenino",
    "Y-Ratio 0.022 compatible con distribución femenina. "
    "Método: cociente lecturas mapeadas a contigs cromosoma Y / total lecturas."
))

# ── 3. Quimiotipo inferido ────────────────────────────────────────────────────

cur.execute("""
    INSERT INTO resultado_quimiotipo_genomico
        (id, analisis_id, quimiotipo_inferido, metodo, notas)
    VALUES (?, ?, ?, ?, ?)
""", (
    uid(), ag_id,
    "tipo_iii",
    "cobertura_alelos_sintetasa",
    "CBDAS y CBCAS con cobertura significativa — genes presentes y funcionales. "
    "THCAS e iCBDAS sin cobertura — ausencia o deleción. "
    "Patrón característico de plantas Tipo III dominantes en CBD."
))

# ── 4. Diversidad genómica ────────────────────────────────────────────────────

cur.execute("""
    INSERT INTO resultado_diversidad (
        id, analisis_id, heterocigosidad_pct, total_variantes,
        variantes_codificantes, variantes_unicas_pct,
        variantes_sinonimas_pct, variantes_missense_pct, notas
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
""", (
    uid(), ag_id,
    17.8,           # heterocigosidad
    9908382,        # 9.908.382 variantes totales
    324703,         # 324.703 en regiones codificantes
    6.3,            # 6.3% variantes únicas de la muestra
    45.2,           # 45.2% variantes sinónimas dentro de codificantes
    42.0,           # 42.0% missense dentro de codificantes
    "Heterocigosidad intermedia (17.8%), apenas por debajo del máximo de la distribución. "
    "6.3% de variantes únicas sugiere divergencia genética respecto a la base de referencia."
))

# ── 5. Cobertura de genes de interés agrocomercial ────────────────────────────
# Fuente: Tabla 2 y Figura 3 del informe SAR1053

genes_cobertura = [
    # (nombre_gen, gen_id, contig, inicio, fin, strand, cob_promedio, presente)
    # Genes de síntesis de cannabinoides — datos de Figura 3
    ("THCAS",    None,             "contig741",  4416190, 4417647, "-", 0.0,  0),  # sin cobertura
    ("CBDAS",    None,             "contig1772", 2082227, 2084599, "+", 32.0, 1),  # cobertura alta
    ("CBCAS",    None,             "contig756",  3099283, 3100740, "+", 28.0, 1),  # cobertura significativa
    ("iCBDAS",   None,             "contig741",  4619024, 4620283, "+", 0.0,  0),  # sin cobertura
    ("OAC",      None,             "contig931",  109787,  110407,  "-", 18.5, 1),
    ("OLS",      None,             "contig931",  117798,  118551,  "-", 21.2, 1),
    # Genes de terpenos
    ("TPS1",     None,             "contig1461", 890599,  896014,  "-", 15.3, 1),
    ("TPS3",     None,             "contig1461", 933677,  945959,  "-", 14.8, 1),
    ("TPS4",     None,             "contig712",  5414994, 5421300, "+", 19.1, 1),
    # Genes de florecimiento
    ("ELF3",     "EFW9900011188",  "contig97",   240607,  245539,  "+", 22.4, 1),
    ("EMF2",     "EFW9900004936",  "contig954",  3047773, 3060458, "+", 17.9, 1),
    ("EMF1-2",   "EFW9900020346",  "contig885",  101,     4409,    "+", 16.2, 1),
    # Genes de síntesis PKS
    ("PKSA-3b",  "EFW9900007670",  "contig705",  2270369, 2272116, "-", 20.8, 1),
    ("PKSB-3",   "EFW9900006784",  "contig93",   3333066, 3340404, "+", 19.4, 1),
    # Genes de respuesta a patógenos
    ("FAD2-2",   None,             "contig83",   1802615, 1803368, "-", 18.7, 1),
    ("FAD7A-1",  None,             "contig510",  68592,   71738,   "+", 21.0, 1),
    # Edestinas
    ("Edestin",  None,             "contig850",  3064861, 3065289, "-", 16.5, 1),
    # AAE
    ("AAE1-3",   "EFW9900021616",  "contig976",  1083077, 1084074, "-", 23.1, 1),
    ("OAC-1",    "EFW9900019680",  "contig931",  117798,  118551,  "-", 20.3, 1),
]

for nombre, gen_id, contig, inicio, fin, strand, cob, presente in genes_cobertura:
    cur.execute("""
        INSERT INTO cobertura_gen (
            id, analisis_id, nombre_gen, gen_id, contig,
            posicion_inicio, posicion_fin, strand, cobertura_promedio, presente
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (uid(), ag_id, nombre, gen_id, contig, inicio, fin, strand, cob, presente))

# ── 6. Variantes en genes de interés ─────────────────────────────────────────
# Fuente: Tabla 1 del informe SAR1053

variantes = [
    # (nombre_gen, gen_id, contig, posicion, cambio_nuc, cambio_prot, tipo, impacto)
    ("PKSA-3b", "EFW9900007670", "contig705", 2271640, "c.298G>A",          "p.Ala100Thr",  "missense",         "moderado"),
    ("EMF1-2",  "EFW9900020346", "contig885", 810,     "c.710A>C",          "p.His237Pro",  "missense",         "moderado"),
    ("PKSB-3",  "EFW9900006784", "contig93",  3339759, "c.1652A>G",         "p.Glu551Gly",  "missense",         "moderado"),
    ("PKSB-3",  "EFW9900006784", "contig93",  3339945, "c.1850_1852dupTGA", "p.Met617dup",  "inframe_insertion","moderado"),
    ("PKSB-3",  "EFW9900006784", "contig93",  3340008, "c.1901C>G",         "p.Ala634Gly",  "missense",         "moderado"),
    ("OAC-1",   "EFW9900019680", "contig931", 118104,  "c.260C>G",          "p.Ser87Cys",   "missense",         "moderado"),
    ("OAC-1",   "EFW9900019680", "contig931", 118179,  "c.185C>T",          "p.Thr62Ile",   "missense",         "moderado"),
    ("EMF2",    "EFW9900004936", "contig954", 3050302, "c.722C>T",          "p.Thr241Ile",  "missense",         "moderado"),
    ("EMF2",    "EFW9900004936", "contig954", 3055694, "c.1205C>T",         "p.Ala402Val",  "missense",         "moderado"),
    ("EMF2",    "EFW9900004936", "contig954", 3055717, "c.1228A>G",         "p.Ser410Gly",  "missense",         "moderado"),
    ("EMF2",    "EFW9900004936", "contig954", 3055804, "c.1315G>C",         "p.Ala439Pro",  "missense",         "moderado"),
    ("EMF2",    "EFW9900004936", "contig954", 3059929, "c.1772A>G",         "p.Gln591Arg",  "missense",         "moderado"),
    ("ELF3",    "EFW9900011188", "contig97",  242064,  "c.358G>A",          "p.Gly120Arg",  "missense",         "moderado"),
    ("ELF3",    "EFW9900011188", "contig97",  242226,  "c.520A>C",          "p.Asn174His",  "missense",         "moderado"),
    ("ELF3",    "EFW9900011188", "contig97",  242478,  "c.772A>G",          "p.Ser258Gly",  "missense",         "moderado"),
    ("ELF3",    "EFW9900011188", "contig97",  242518,  "c.812G>C",          "p.Gly271Ala",  "missense",         "moderado"),
    ("ELF3",    "EFW9900011188", "contig97",  244297,  "c.1466G>A",         "p.Ser489Asn",  "missense",         "moderado"),
    ("ELF3",    "EFW9900011188", "contig97",  244461,  "c.1630A>G",         "p.Thr544Ala",  "missense",         "moderado"),
    ("ELF3",    "EFW9900011188", "contig97",  244625,  "c.1803_1805delTCA", "p.His601del",  "inframe_deletion", "moderado"),
    ("ELF3",    "EFW9900011188", "contig97",  244797,  "c.1966C>G",         "p.Pro656Ala",  "missense",         "moderado"),
    ("ELF3",    "EFW9900011188", "contig97",  244972,  "c.2141C>G",         "p.Pro714Arg",  "missense",         "moderado"),
    ("ELF3",    "EFW9900011188", "contig97",  245029,  "c.2198G>T",         "p.Arg733Leu",  "missense",         "moderado"),
    ("AAE1-3",  "EFW9900021616", "contig976", 1083108, "c.746G>C",          "p.Ser249Thr",  "missense",         "moderado"),
    ("AAE1-3",  "EFW9900021616", "contig976", 1083187, "c.667G>A",          "p.Val223Ile",  "missense",         "moderado"),
    ("AAE1-3",  "EFW9900021616", "contig976", 1083220, "c.634G>C",          "p.Gly212Arg",  "missense",         "moderado"),
]

for nombre, gen_id, contig, pos, cnuc, cprot, tipo, impacto in variantes:
    cur.execute("""
        INSERT INTO variante_gen_interes (
            id, analisis_id, nombre_gen, gen_id, contig, posicion,
            cambio_nucleotido, cambio_proteina, tipo_variante, impacto
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (uid(), ag_id, nombre, gen_id, contig, pos, cnuc, cprot, tipo, impacto))

# ── 7. Similitud genética ─────────────────────────────────────────────────────

cur.execute("""
    INSERT INTO resultado_similitud_genomica
        (id, analisis_id, variedad_referencia, metodo, nivel_similitud, notas)
    VALUES (?, ?, ?, ?, ?, ?)
""", (
    uid(), ag_id,
    "BigE",
    "PCA + dendrograma distancias genéticas",
    "moderada",
    "Mayor similitud genética con variedad BigE (Tipo II) en base de datos Canndico BioData. "
    "6.3% de variantes únicas no representadas en la base de referencia."
))

conn.commit()

# ── Resumen ───────────────────────────────────────────────────────────────────

print("\nDatos genómicos SAR1053 cargados.\n")
tablas = [
    "analisis_genomico", "resultado_sexo", "resultado_quimiotipo_genomico",
    "resultado_diversidad", "cobertura_gen", "variante_gen_interes",
    "resultado_similitud_genomica"
]
for tabla in tablas:
    count = cur.execute(f"SELECT COUNT(*) FROM {tabla}").fetchone()[0]
    print(f"  {tabla:<35} {count:>4} filas")

conn.close()
