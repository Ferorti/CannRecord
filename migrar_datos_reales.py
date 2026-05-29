"""
migrar_datos_reales.py — Entidades base de la plataforma Canndico.

Primer script a ejecutar después de aplicar los schemas.
Establece: organizaciones, sitios, zonas, variedades, quimiotipos,
aliases, fuentes de propagación y usuarios. No toca datos operacionales.

Uso:
    python migrar_datos_reales.py
"""

import json
import pathlib
import sqlite3

DB_PATH = pathlib.Path(__file__).resolve().parent / "cannabis_demo.db"


# ── ORGANIZACIONES ─────────────────────────────────────────────────────────────

ORG_CANNDICO = "org-canndico-001"
ORG_CEIS     = "org-ceis-001"
ORG_NISOR    = "org-nisor-001"


# ── SITIOS ─────────────────────────────────────────────────────────────────────

SITIO_INTA  = "sitio-inta-oliveros-001"
SITIO_NISOR = "sitio-nisor-laguna-paiva-001"


# ── ZONAS ──────────────────────────────────────────────────────────────────────

ZONA_INV1     = "zona-inv1-001"
ZONA_INV2     = "zona-inv2-001"
ZONA_EXTERIOR = "zona-exterior-001"
ZONA_INV1_SA  = "zona-inv1-sector-a-001"
ZONA_INV1_SB  = "zona-inv1-sector-b-001"
ZONA_INV2_SA  = "zona-inv2-sector-a-001"
ZONA_INV2_SB  = "zona-inv2-sector-b-001"


# ── VARIEDADES ─────────────────────────────────────────────────────────────────

CV_C1QCBD  = "cv-c1qcbd-001"
CV_AROMITO = "cv-aromito-001"
CV_JAGGK   = "cv-jaggkush-001"
CV_DEEPM   = "cv-deepmandarine-001"
CV_ORIGAM  = "cv-origamnesia-001"


# ── QUIMIOTIPOS ────────────────────────────────────────────────────────────────

QT_C1QCBD  = "qt-c1qcbd-001"
QT_AROMITO = "qt-aromito-001"
QT_JAGGK   = "qt-jaggkush-001"
QT_DEEPM   = "qt-deepmandarine-001"
QT_ORIGAM  = "qt-origamnesia-001"


# ── ALIASES ────────────────────────────────────────────────────────────────────

AL_C1QCBD_MERCADO     = "al-c1qcbd-mercado-001"
AL_C1QCBD_REGULATORIO = "al-c1qcbd-regulatorio-001"
AL_AROMITO            = "al-aromito-mercado-001"
AL_JAGGK              = "al-jaggkush-mercado-001"
AL_DEEPM              = "al-deepmandarine-mercado-001"
AL_ORIGAM             = "al-origamnesia-mercado-001"


# ── FUENTES DE PROPAGACIÓN ─────────────────────────────────────────────────────

FP_C1QCBD = "fp-c1qcbd-ceis-2024-001"
FP_AROMITO = "fp-aromito-nisor-2025-001"
FP_JAGGK   = "fp-jaggkush-ceis-2024-001"
FP_DEEPM   = "fp-deepmandarine-ceis-2024-001"
FP_ORIGAM  = "fp-origamnesia-ceis-2024-001"


# ── USUARIOS ───────────────────────────────────────────────────────────────────

USR_FERNANDO = "usr-fernando-orti-001"
USR_LUCAS    = "usr-lucas-pereyra-001"


# ══════════════════════════════════════════════════════════════════════════════


def _js(obj):
    return json.dumps(obj, ensure_ascii=False)


def main():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    cur = conn.cursor()

    # Columna extra en cultivar — presente en nuevos schemas; se agrega si falta.
    try:
        cur.execute("ALTER TABLE cultivar ADD COLUMN extra TEXT")
        conn.commit()
    except sqlite3.OperationalError:
        pass

    # Columna notas en sitio — no está en schema.sql base; se agrega si falta.
    try:
        cur.execute("ALTER TABLE sitio ADD COLUMN notas TEXT")
        conn.commit()
    except sqlite3.OperationalError:
        pass

    # ── ORGANIZACIONES ─────────────────────────────────────────────────────────

    cur.executemany(
        "INSERT OR IGNORE INTO organizacion (id, nombre, pais, region, plan) VALUES (?,?,?,?,?)",
        [
            (ORG_CANNDICO, "Canndico SRL", "Argentina", "Santa Fe", "profesional"),
            (ORG_CEIS,     "CEIS",         "Argentina", "Santa Fe", "demo"),
            (ORG_NISOR,    "NISOR SRL",    "Argentina", "Santa Fe", "demo"),
        ],
    )

    # ── SITIOS ─────────────────────────────────────────────────────────────────

    cur.executemany(
        """INSERT OR IGNORE INTO sitio
           (id, org_id, nombre, tipo, direccion, latitud, longitud, notas)
           VALUES (?,?,?,?,?,?,?,?)""",
        [
            (
                SITIO_INTA, ORG_CANNDICO,
                "EEA INTA Oliveros",
                "outdoor",
                "Ruta Nacional 11 km 353, Oliveros, Santa Fe",
                -32.5619972, -60.8563279,
                None,
            ),
            (
                SITIO_NISOR, ORG_NISOR,
                "Planta de Secado NISOR — Laguna Paiva",
                "indoor",
                "Laguna Paiva, Santa Fe",
                None, None,
                "Capacidad deshumidificación 200 L/día. Temp: 14.4–16.6°C. HR: 58–71%. Tiempo secado: 7–10 días.",
            ),
        ],
    )

    # ── ZONAS (todas bajo SITIO_INTA) ──────────────────────────────────────────
    # Orden de inserción: raíces primero para que las FK de zona_padre_id sean válidas.

    cur.executemany(
        """INSERT OR IGNORE INTO zona
           (id, sitio_id, zona_padre_id, nombre, nivel, area_m2, notas)
           VALUES (?,?,?,?,?,?,?)""",
        [
            # Zonas raíz
            (
                ZONA_INV1, SITIO_INTA, None,
                "Invernadero 1 — Vegetativo", "sala", 600.0,
                "Luz artificial LED. Macetas 1.5L a 15L. Fase vegetativa.",
            ),
            (
                ZONA_INV2, SITIO_INTA, None,
                "Invernadero 2 — Floración", "sala", 600.0,
                "Sistema blackout automatizado para inducción fotoperíodo. Fase floración.",
            ),
            (
                ZONA_EXTERIOR, SITIO_INTA, None,
                "Predio Exterior", "campo", 5000.0,
                "0.5 ha autorizadas. Muro perimetral 2m + concertina.",
            ),
            # Sectores hijos de Invernadero 1
            (ZONA_INV1_SA, SITIO_INTA, ZONA_INV1, "Sector A", "sector", None, None),
            (ZONA_INV1_SB, SITIO_INTA, ZONA_INV1, "Sector B", "sector", None, None),
            # Sectores hijos de Invernadero 2
            (ZONA_INV2_SA, SITIO_INTA, ZONA_INV2, "Sector A", "sector", None, None),
            (ZONA_INV2_SB, SITIO_INTA, ZONA_INV2, "Sector B", "sector", None, None),
        ],
    )

    # ── VARIEDADES ─────────────────────────────────────────────────────────────
    # Orden canónico: C1-QCBD → Aromito → Jagg Kush → Deep Mandarine → Original Amnesia

    cur.executemany(
        """INSERT OR IGNORE INTO cultivar
           (id, org_id, nombre_canonico, nombre_criador, notas, extra)
           VALUES (?,?,?,?,?,?)""",
        [
            (
                CV_C1QCBD, ORG_CANNDICO,
                "C1-QCBD", "Canndico SRL",
                "Cepa rica en CBD, bajo THC. Alta tolerancia a climas templados. Variedad productiva principal.",
                _js({
                    "dominancia": "indica 80% sativa 20%",
                    "floracion_dias": 63,
                    "aroma": ["frutal", "floral", "terroso"],
                    "uso_medicinal": ["dolor crónico", "epilepsia", "ansiedad"],
                    "anotaciones": ["resistente a plagas", "resistente a altas temperaturas"],
                }),
            ),
            (
                CV_AROMITO, ORG_CANNDICO,
                "Aromito", "NISOR SRL",
                "Variedad adaptada al clima del litoral argentino. Alta tolerancia a temperaturas elevadas.",
                _js({
                    "dominancia": "indica 80% sativa 20%",
                    "floracion_dias": 70,
                    "aroma": ["jengibre", "cítrico", "notas de diesel"],
                    "rendimiento": "600 gr/planta en exterior",
                    "uso_medicinal": ["dolor crónico", "epilepsia", "ansiedad"],
                    "anotaciones": ["resistente a plagas", "adaptada al litoral argentino"],
                }),
            ),
            (
                CV_JAGGK, ORG_CANNDICO,
                "Jagg Kush", "Canndico SRL",
                "Material vegetal para secuenciación genómica inicial. Sin cultivo productivo activo.",
                _js({"uso": "genomica", "aroma": ["terroso", "especiado"]}),
            ),
            (
                CV_DEEPM, ORG_CANNDICO,
                "Deep Mandarine", "Canndico SRL",
                "Material vegetal para secuenciación genómica inicial. Sin cultivo productivo activo.",
                _js({"uso": "genomica", "aroma": ["cítrico", "frutal"]}),
            ),
            (
                CV_ORIGAM, ORG_CANNDICO,
                "Original Amnesia", "Canndico SRL",
                "Material vegetal para secuenciación genómica inicial. Sin cultivo productivo activo.",
                _js({"uso": "genomica", "aroma": ["cítrico", "especiado"]}),
            ),
        ],
    )

    # ── QUIMIOTIPOS ────────────────────────────────────────────────────────────

    cur.executemany(
        """INSERT OR IGNORE INTO quimiotipo_cultivar
           (id, cultivar_id, quimiotipo, thc_pct_min, thc_pct_max, cbd_pct_min, cbd_pct_max)
           VALUES (?,?,?,?,?,?,?)""",
        [
            (QT_C1QCBD,  CV_C1QCBD,  "tipo_iii",  0.1,  0.5,  10.0, 18.0),
            (QT_AROMITO, CV_AROMITO, "tipo_iii",  0.1,  0.3,  10.0, 16.0),
            (QT_JAGGK,   CV_JAGGK,  "tipo_i",   16.0, 20.0,   0.1,  0.5),
            (QT_DEEPM,   CV_DEEPM,  "tipo_ii",   5.0, 10.0,  10.0, 16.0),
            (QT_ORIGAM,  CV_ORIGAM, "tipo_i",   18.0, 24.0,   0.05, 0.3),
        ],
    )

    # ── ALIASES ────────────────────────────────────────────────────────────────

    cur.executemany(
        "INSERT OR IGNORE INTO alias_cultivar (id, cultivar_id, alias, fuente) VALUES (?,?,?,?)",
        [
            (AL_C1QCBD_MERCADO,     CV_C1QCBD,  "Queen CBD",        "mercado"),
            (AL_C1QCBD_REGULATORIO, CV_C1QCBD,  "C1-QCBD",          "regulatorio"),
            (AL_AROMITO,            CV_AROMITO,  "Aromito",          "mercado"),
            (AL_JAGGK,              CV_JAGGK,    "Jagg Kush",        "mercado"),
            (AL_DEEPM,              CV_DEEPM,    "Deep Mandarine",   "mercado"),
            (AL_ORIGAM,             CV_ORIGAM,   "Original Amnesia", "mercado"),
        ],
    )

    # ── FUENTES DE PROPAGACIÓN ─────────────────────────────────────────────────

    cur.executemany(
        """INSERT OR IGNORE INTO fuente_propagacion
           (id, cultivar_id, tipo, proveedor, fecha_adquisicion, codigo_lote, extra, notas)
           VALUES (?,?,?,?,?,?,?,?)""",
        [
            (
                FP_C1QCBD, CV_C1QCBD,
                "lote_esqueje", "CEIS", "2024-02-02",
                "ESQ-CEIS-C1QCBD-2024-01",
                _js({
                    "cantidad_plantines": 550,
                    "supervivencia_traslado_pct": 66.5,
                    "autorizacion_fecha": "2024-02-02",
                    "contenedor_destino": "maceta_15L",
                }),
                None,
            ),
            (
                FP_AROMITO, CV_AROMITO,
                "lote_semilla", "NISOR SRL", "2025-01-15",
                "SEM-NISOR-AROMITO-2025-01",
                _js({
                    "cantidad_semillas": 1000,
                    "intercambio": "secuenciación + material seco C1-QCBD",
                }),
                None,
            ),
            (
                FP_JAGGK, CV_JAGGK,
                "lote_esqueje", "CEIS", "2024-02-02",
                "ESQ-CEIS-JK-2024-01",
                None,
                "Esqueje único para secuenciación genómica inicial.",
            ),
            (
                FP_DEEPM, CV_DEEPM,
                "lote_esqueje", "CEIS", "2024-02-02",
                "ESQ-CEIS-DM-2024-01",
                None,
                "Esqueje único para secuenciación genómica inicial.",
            ),
            (
                FP_ORIGAM, CV_ORIGAM,
                "lote_esqueje", "CEIS", "2024-02-02",
                "ESQ-CEIS-OA-2024-01",
                None,
                "Esqueje único para secuenciación genómica inicial.",
            ),
        ],
    )

    # ── USUARIOS ───────────────────────────────────────────────────────────────

    cur.executemany(
        "INSERT OR IGNORE INTO usuario (id, email, nombre) VALUES (?,?,?)",
        [
            (USR_FERNANDO, "admin@canndico.net", "Fernando Orti"),
            (USR_LUCAS,    "campo@canndico.net", "Lucas Pereyra"),
        ],
    )

    # ── MEMBRESÍAS ─────────────────────────────────────────────────────────────
    # rol CHECK en schema: 'admin', 'tecnico', 'operador_campo'

    cur.executemany(
        "INSERT OR IGNORE INTO membresia_organizacion (usuario_id, org_id, rol) VALUES (?,?,?)",
        [
            (USR_FERNANDO, ORG_CANNDICO, "admin"),
            (USR_LUCAS,    ORG_CANNDICO, "operador_campo"),
        ],
    )

    conn.commit()
    conn.close()

    # ── RESUMEN ────────────────────────────────────────────────────────────────

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    tablas = [
        "organizacion",
        "sitio",
        "zona",
        "cultivar",
        "quimiotipo_cultivar",
        "alias_cultivar",
        "fuente_propagacion",
        "usuario",
        "membresia_organizacion",
    ]
    print("\nEntidades base cargadas:")
    for tabla in tablas:
        n = cur.execute(f"SELECT COUNT(*) FROM {tabla}").fetchone()[0]
        print(f"  {tabla:<28} {n:>3} filas")
    conn.close()
    print()


if __name__ == "__main__":
    main()
