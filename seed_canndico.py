"""
seed_canndico.py — Datos operativos Canndico / INTA Oliveros.

Requiere que migrar_datos_reales.py ya haya sido ejecutado.
Carga: ciclos N-01, EX-01 y N-02; lotes de cultivo; 75 plantas
etiquetadas; lotes de cosecha; muestras y resultados HPLC-UV;
eventos de tratamiento; hitos SENASA; sensores y lecturas ambientales;
módulo de semillas Aromito.

Uso:
    python seed_canndico.py
"""

import json
import pathlib
import random
import sqlite3
from datetime import datetime, timedelta

from migrar_datos_reales import (
    CV_AROMITO,
    CV_C1QCBD,
    FP_AROMITO,
    FP_C1QCBD,
    ORG_CANNDICO,
    SITIO_INTA,
    USR_LUCAS,
    ZONA_EXTERIOR,
    ZONA_INV2,
)

DB_PATH = pathlib.Path(__file__).resolve().parent / "cannabis_demo.db"
random.seed(42)


# ── HELPERS ───────────────────────────────────────────────────────────────────


def _js(obj) -> str:
    return json.dumps(obj, ensure_ascii=False)


# ── IDs FIJOS ─────────────────────────────────────────────────────────────────

CICLO_N01  = "ciclo-n01-001"
CICLO_EX01 = "ciclo-ex01-001"
CICLO_N02  = "ciclo-n02-001"

LC_N01_C1  = "lc-n01-c1qcbd-001"
LC_EX01_C1 = "lc-ex01-c1qcbd-001"
LC_EX01_AR = "lc-ex01-aromito-001"
LC_N02_AR  = "lc-n02-aromito-001"
LC_N02_C1  = "lc-n02-c1qcbd-001"

LCOS_N01_C1  = "lcos-n01-c1-001"
LCOS_EX01_C1 = "lcos-ex01-c1-001"
LCOS_EX01_AR = "lcos-ex01-ar-001"
LCOS_N02_AR  = "lcos-n02-ar-001"
LCOS_N02_C1  = "lcos-n02-c1-001"

MUE_N01_C1  = "mue-n01-c1-001"
MUE_N02_C1  = "mue-n02-c1-001"
MUE_EX01_C1 = "mue-ex01-c1-001"
MUE_N02_AR  = "mue-n02-ar-001"
MUE_EX01_AR = "mue-ex01-ar-001"

RL_N01_C1  = "rl-n01-c1-001"
RL_N02_C1  = "rl-n02-c1-001"
RL_EX01_C1 = "rl-ex01-c1-001"
RL_N02_AR  = "rl-n02-ar-001"
RL_EX01_AR = "rl-ex01-ar-001"

HR_N01_AUTCULT = "hr-n01-autcult-001"
HR_N01_AUTCOS  = "hr-n01-autcos-001"
HR_N02_AUTCULT = "hr-n02-autcult-001"
HR_N02_AUTCOS  = "hr-n02-autcos-001"

SENSOR_SHT31 = "sensor-sht31-inv2-001"
SENSOR_SCD40 = "sensor-scd40-inv2-001"
SENSOR_DAVIS = "sensor-davis-ext-001"

LS_AROMITO     = "ls-nisor-aromito-2025-01"
MS_AR_SIEMBRA  = "ms-ar-siembra-001"
MS_AR_DESCARTE = "ms-ar-descarte-001"
EG_N02_AR      = "eg-n02-ar-001"


def main():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    def ig(tabla, **kw):
        cols = ", ".join(kw)
        ph   = ", ".join(["?"] * len(kw))
        cur.execute(
            f"INSERT OR IGNORE INTO {tabla} ({cols}) VALUES ({ph})",
            list(kw.values()),
        )

    # ── CICLOS DE CULTIVO ──────────────────────────────────────────────────────

    cur.executemany(
        """INSERT OR IGNORE INTO ciclo_cultivo
           (id, sitio_id, cultivar_id, nombre, fecha_inicio, fecha_fin, estado, notas)
           VALUES (?,?,?,?,?,?,?,?)""",
        [
            (
                CICLO_N01, SITIO_INTA, CV_C1QCBD,
                "Lote N-01 — C1-QCBD Invernadero",
                "2024-02-02", "2024-12-18", "completado",
                "550 plantines CEIS. Trasplante a macetas 15L. 505 plantas cosechadas.",
            ),
            (
                CICLO_EX01, SITIO_INTA, CV_C1QCBD,
                "Lote EX-01 — Exterior Mixto",
                "2024-10-01", "2025-01-20", "completado",
                "Ensayo exterior 0.5 ha. 40 Aromito + 40 C1-QCBD. Objetivo: densidades y adaptabilidad.",
            ),
            (
                CICLO_N02, SITIO_INTA, CV_AROMITO,
                "Lote N-02 — Aromito + C1-QCBD Invernadero",
                "2025-03-15", "2025-06-05", "completado",
                "1.000 semillas Aromito de NISOR SRL. 472 plantas cosechadas.",
            ),
        ],
    )

    # ── LOTES DE CULTIVO ───────────────────────────────────────────────────────

    cur.executemany(
        """INSERT OR IGNORE INTO lote_cultivo
           (id, ciclo_cultivo_id, nombre, fecha_cosecha_real, cantidad_plantas)
           VALUES (?,?,?,?,?)""",
        [
            (LC_N01_C1,  CICLO_N01,  "Lote N-01 — C1-QCBD",           "2024-12-18", 505),
            (LC_EX01_C1, CICLO_EX01, "Lote EX-01 — C1-QCBD Exterior", "2025-01-20",  40),
            (LC_EX01_AR, CICLO_EX01, "Lote EX-01 — Aromito Exterior",  "2025-01-20",  40),
            (LC_N02_AR,  CICLO_N02,  "Lote N-02 — Aromito",            "2025-06-05", 472),
            (LC_N02_C1,  CICLO_N02,  "Lote N-02 — C1-QCBD",           "2025-06-05",  28),
        ],
    )

    # ── PLANTAS (15 individuales por lote) ────────────────────────────────────

    # (lote_id, tag_prefix, fp_id, zona_id, fecha_plantacion, fecha_egreso)
    config_plantas = [
        (LC_N01_C1,  "INTA-N01-C1",  FP_C1QCBD, ZONA_INV2,    "2024-02-15", "2024-12-18"),
        (LC_EX01_C1, "INTA-EX01-C1", FP_C1QCBD, ZONA_EXTERIOR, "2024-10-05", "2025-01-20"),
        (LC_EX01_AR, "INTA-EX01-AR", FP_AROMITO, ZONA_EXTERIOR, "2024-10-05", "2025-01-20"),
        (LC_N02_AR,  "INTA-N02-AR",  FP_AROMITO, ZONA_INV2,    "2025-03-20", "2025-06-05"),
        (LC_N02_C1,  "INTA-N02-C1",  FP_C1QCBD, ZONA_INV2,    "2025-03-20", "2025-06-05"),
    ]

    for lote_id, prefijo, fp_id, zona_id, fecha_plant, fecha_egreso in config_plantas:
        for i in range(1, 16):
            tag = f"{prefijo}-{i:03d}"
            pid = f"planta-{tag.lower()}"
            ig(
                "planta",
                id=pid,
                fuente_propagacion_id=fp_id,
                zona_id=zona_id,
                codigo_tag=tag,
                sexo="hembra",
                fecha_plantacion=fecha_plant,
                estado="cosechada",
                etapa_fenologica="cosechada",
            )
            cur.execute(
                """INSERT OR IGNORE INTO lote_cultivo_planta
                   (lote_cultivo_id, planta_id, fecha_ingreso, fecha_egreso, motivo_egreso)
                   VALUES (?,?,?,?,?)""",
                (lote_id, pid, fecha_plant, fecha_egreso, "cosecha"),
            )

    # ── LOTES DE COSECHA ──────────────────────────────────────────────────────
    # N-02 total: 65.0 + 6.85 = 71.85 kg fresco / 16.8 + 1.7 = 18.50 kg seco

    cur.executemany(
        """INSERT OR IGNORE INTO lote_cosecha
           (id, lote_cultivo_id, fecha_cosecha, peso_fresco_kg, peso_seco_kg,
            metodo_cosecha, usuario_operador_id, notas)
           VALUES (?,?,?,?,?,?,?,?)""",
        [
            (
                LCOS_N01_C1, LC_N01_C1, "2024-12-18",
                138.87, None, "manual", USR_LUCAS,
                "Secado en instalaciones NISOR SRL, Laguna Paiva. 14.4–16.6°C, 58–71% HR, 7–10 días.",
            ),
            (
                LCOS_EX01_C1, LC_EX01_C1, "2025-01-20",
                22.0, 4.6, "manual", USR_LUCAS,
                "Ensayo exterior. Rendimiento ~0.55 kg fresco/planta.",
            ),
            (
                LCOS_EX01_AR, LC_EX01_AR, "2025-01-20",
                24.0, 5.0, "manual", USR_LUCAS,
                "Ensayo exterior. Primera evaluación adaptabilidad Aromito en Oliveros.",
            ),
            (
                LCOS_N02_AR, LC_N02_AR, "2025-06-05",
                65.0, 16.8, "manual", USR_LUCAS,
                "Ciclo N-02 principal. Semillas NISOR SRL.",
            ),
            (
                LCOS_N02_C1, LC_N02_C1, "2025-06-05",
                6.85, 1.7, "manual", USR_LUCAS,
                "Lote complementario C1-QCBD en ciclo N-02.",
            ),
        ],
    )

    # ── MUESTRAS (orden canónico: C1-QCBD primero) ────────────────────────────

    LAB_UNR  = "UNR — Facultad de Bioquímica y Ciencias Biológicas"
    LAB_INCAPE = "UNL (FBCB) / INCAPE"

    muestras = [
        (MUE_N01_C1,  LCOS_N01_C1,  "MUE-N01-C1-001",  "2024-12-18", LAB_UNR),
        (MUE_N02_C1,  LCOS_N02_C1,  "MUE-N02-C1-001",  "2025-06-05", LAB_UNR),
        (MUE_EX01_C1, LCOS_EX01_C1, "MUE-EX01-C1-001", "2025-01-20", LAB_UNR),
        (MUE_N02_AR,  LCOS_N02_AR,  "MUE-N02-AR-001",  "2025-06-05", LAB_INCAPE),
        (MUE_EX01_AR, LCOS_EX01_AR, "MUE-EX01-AR-001", "2025-01-20", LAB_INCAPE),
    ]

    for mid, lcos_id, cod_lab, fecha_rec, lab in muestras:
        ig(
            "muestra",
            id=mid,
            lote_cosecha_id=lcos_id,
            tipo_tejido="flor",
            fecha_recoleccion=fecha_rec,
            usuario_recolector_id=USR_LUCAS,
            codigo_laboratorio=cod_lab,
            cadena_custodia=_js([{
                "transferido_a": lab,
                "fecha": fecha_rec,
                "metodo": "envío_refrigerado",
            }]),
            estado="analizada",
        )

    # ── RESULTADOS DE LABORATORIO ─────────────────────────────────────────────

    resultados = [
        (RL_N01_C1,  MUE_N01_C1,  "2025-01-10", LAB_UNR),
        (RL_N02_C1,  MUE_N02_C1,  "2025-06-20", LAB_UNR),
        (RL_EX01_C1, MUE_EX01_C1, "2025-02-05", LAB_UNR),
        (RL_N02_AR,  MUE_N02_AR,  "2025-06-20", LAB_INCAPE),
        (RL_EX01_AR, MUE_EX01_AR, "2025-02-05", LAB_INCAPE),
    ]

    for rid, mid, fecha_anal, lab in resultados:
        ig(
            "resultado_laboratorio",
            id=rid,
            muestra_id=mid,
            nombre_laboratorio=lab,
            metodo="HPLC-UV",
            fecha_analisis=fecha_anal,
            estado="validado",
        )

    # ── ÍTEMS DE RESULTADOS ───────────────────────────────────────────────────
    # C1-QCBD tipo III: CBDA 12.0–14.5%, CBD 0.8–1.2%, THCA 0.10–0.20%, THC <0.10%
    # Aromito tipo III: CBDA 11.0–13.5%, CBD 0.7–1.0%, THCA 0.10–0.20%, THC <0.10%

    perfiles = {
        RL_N01_C1: [
            ("CBDA",          "canabinoide", 13.8,  "%m/m"),
            ("CBD",           "canabinoide",  1.10, "%m/m"),
            ("THCA",          "canabinoide",  0.15, "%m/m"),
            ("THC",           "canabinoide",  0.08, "%m/m"),
            ("Mirceno",       "terpeno",      0.45, "%m/m"),
            ("Limoneno",      "terpeno",      0.38, "%m/m"),
            ("Linalool",      "terpeno",      0.22, "%m/m"),
            ("β-Cariofileno", "terpeno",      0.31, "%m/m"),
            ("α-Pineno",      "terpeno",      0.15, "%m/m"),
        ],
        RL_N02_C1: [
            ("CBDA",          "canabinoide", 12.5,  "%m/m"),
            ("CBD",           "canabinoide",  0.90, "%m/m"),
            ("THCA",          "canabinoide",  0.18, "%m/m"),
            ("THC",           "canabinoide",  0.07, "%m/m"),
            ("Mirceno",       "terpeno",      0.47, "%m/m"),
            ("Limoneno",      "terpeno",      0.36, "%m/m"),
            ("Linalool",      "terpeno",      0.21, "%m/m"),
            ("β-Cariofileno", "terpeno",      0.29, "%m/m"),
            ("α-Pineno",      "terpeno",      0.14, "%m/m"),
        ],
        RL_EX01_C1: [
            ("CBDA",          "canabinoide", 14.2,  "%m/m"),
            ("CBD",           "canabinoide",  1.00, "%m/m"),
            ("THCA",          "canabinoide",  0.12, "%m/m"),
            ("THC",           "canabinoide",  0.09, "%m/m"),
            ("Mirceno",       "terpeno",      0.43, "%m/m"),
            ("Limoneno",      "terpeno",      0.39, "%m/m"),
            ("Linalool",      "terpeno",      0.23, "%m/m"),
            ("β-Cariofileno", "terpeno",      0.32, "%m/m"),
            ("α-Pineno",      "terpeno",      0.16, "%m/m"),
        ],
        RL_N02_AR: [
            ("CBDA",          "canabinoide", 12.8,  "%m/m"),
            ("CBD",           "canabinoide",  0.85, "%m/m"),
            ("THCA",          "canabinoide",  0.16, "%m/m"),
            ("THC",           "canabinoide",  0.07, "%m/m"),
            ("Mirceno",       "terpeno",      0.52, "%m/m"),
            ("Limoneno",      "terpeno",      0.29, "%m/m"),
            ("Linalool",      "terpeno",      0.18, "%m/m"),
            ("β-Cariofileno", "terpeno",      0.28, "%m/m"),
            ("α-Pineno",      "terpeno",      0.12, "%m/m"),
        ],
        RL_EX01_AR: [
            ("CBDA",          "canabinoide", 11.5,  "%m/m"),
            ("CBD",           "canabinoide",  0.92, "%m/m"),
            ("THCA",          "canabinoide",  0.14, "%m/m"),
            ("THC",           "canabinoide",  0.08, "%m/m"),
            ("Mirceno",       "terpeno",      0.49, "%m/m"),
            ("Limoneno",      "terpeno",      0.31, "%m/m"),
            ("Linalool",      "terpeno",      0.17, "%m/m"),
            ("β-Cariofileno", "terpeno",      0.26, "%m/m"),
            ("α-Pineno",      "terpeno",      0.11, "%m/m"),
        ],
    }

    for rid, items in perfiles.items():
        for idx, (analito, cat, valor, unidad) in enumerate(items, 1):
            ig(
                "item_resultado_laboratorio",
                id=f"irl-{rid}-{idx:02d}",
                resultado_lab_id=rid,
                nombre_analito=analito,
                categoria_analito=cat,
                valor=valor,
                unidad=unidad,
                lod=0.01,
                loq=0.05,
                sobre_loq=1,
                flag_qc="ok",
            )

    # ── EVENTOS DE TRATAMIENTO ────────────────────────────────────────────────
    # tipo_evento CHECK: riego, nutricion, ipm, cambio_luz, poda, conduccion,
    #                    estres, trasplante, otro
    # "siembra" no está en el CHECK — se registra como "otro"

    # (id, fecha, tipo, lote_id, zona_id, dur_min, notas, params_json)
    eventos = [
        # ── Obligatorios ──────────────────────────────────────────────────────
        (
            "evt-n01-trasplante-001", "2024-02-15", "trasplante",
            LC_N01_C1, ZONA_INV2, 120,
            "Trasplante plantines CEIS a macetas 15L",
            _js({"contenedor_origen": "almacigo_1.5L",
                 "contenedor_destino": "maceta_15L", "plantas": 505}),
        ),
        (
            "evt-n01-ipm-001", "2024-04-01", "ipm",
            LC_N01_C1, ZONA_INV2, 90,
            "Control biológico preventivo",
            _js({"metodo": "ácaros y insectos benéficos", "agroquimicos": False}),
        ),
        (
            "evt-n01-helada-001", "2024-07-15", "estres",
            LC_N01_C1, ZONA_INV2, None,
            "Helada — recuperación exitosa",
            _js({"tipo_estres": "helada", "resultado": "recuperacion_exitosa"}),
        ),
        (
            "evt-ex01-siembra-c1-001", "2024-10-05", "otro",
            LC_EX01_C1, ZONA_EXTERIOR, 180,
            "Siembra lote exterior C1-QCBD", None,
        ),
        (
            "evt-ex01-siembra-ar-001", "2024-10-05", "otro",
            LC_EX01_AR, ZONA_EXTERIOR, 180,
            "Siembra lote exterior Aromito", None,
        ),
        (
            "evt-n02-trasplante-001", "2025-03-20", "trasplante",
            LC_N02_AR, ZONA_INV2, 120,
            "Trasplante almácigos N-02 Aromito a macetas 15L",
            _js({"contenedor_origen": "almacigo_1.5L",
                 "contenedor_destino": "maceta_15L", "plantas": 472}),
        ),
        # ── Adicionales (8) ───────────────────────────────────────────────────
        (
            "evt-n01-nutricion-veg-001", "2024-03-15", "nutricion",
            LC_N01_C1, ZONA_INV2, 60,
            "Fertilización fase vegetativa N-01",
            _js({"producto": "Nitromag 18-6-12",
                 "dosis_ml_l": 2.5, "ec_target": 1.2, "ph_target": 6.5}),
        ),
        (
            "evt-n01-riego-001", "2024-05-01", "riego",
            LC_N01_C1, ZONA_INV2, 30,
            "Riego regular — vegetativo tardío",
            _js({"volumen_l": 600, "ec_target": 1.3, "ph_target": 6.4}),
        ),
        (
            "evt-n01-poda-001", "2024-06-01", "poda",
            LC_N01_C1, ZONA_INV2, 90,
            "Defoliación parcial pre-floración",
            _js({"tipo": "defoliacion_parcial", "plantas_intervenidas": 505}),
        ),
        (
            "evt-n01-cambio-luz-001", "2024-08-01", "cambio_luz",
            LC_N01_C1, ZONA_INV2, 15,
            "Inducción fotoperíodo — inicio floración blackout",
            _js({"horas_luz": 12, "horas_oscuridad": 12,
                 "sistema": "blackout_automatizado"}),
        ),
        (
            "evt-n01-nutricion-flo-001", "2024-11-01", "nutricion",
            LC_N01_C1, ZONA_INV2, 60,
            "Fertilización floración tardía N-01",
            _js({"producto": "PK Booster 0-15-15",
                 "dosis_ml_l": 3.0, "ec_target": 1.8, "ph_target": 6.0}),
        ),
        (
            "evt-ex01-ipm-001", "2024-11-15", "ipm",
            LC_EX01_C1, ZONA_EXTERIOR, 60,
            "Control preventivo trips y araña roja — exterior",
            _js({"producto": "Beauveria bassiana", "dosis": "2g/L",
                 "plaga_objetivo": "trips"}),
        ),
        (
            "evt-n02-nutricion-001", "2025-04-10", "nutricion",
            LC_N02_AR, ZONA_INV2, 60,
            "Fertilización vegetativa N-02 Aromito",
            _js({"producto": "Flora Series Grow 2-1-6",
                 "dosis_ml_l": 2.5, "ec_target": 1.2, "ph_target": 6.5}),
        ),
        (
            "evt-n02-riego-001", "2025-05-01", "riego",
            LC_N02_AR, ZONA_INV2, 30,
            "Riego floración N-02 Aromito",
            _js({"volumen_l": 700, "ec_target": 1.6, "ph_target": 6.2}),
        ),
    ]

    for (evt_id, fecha_evt, tipo, lote_id, zona_id,
         dur, notas_evt, params) in eventos:
        ig(
            "evento_tratamiento",
            id=evt_id,
            lote_cultivo_id=lote_id,
            zona_id=zona_id,
            tipo_evento=tipo,
            timestamp=f"{fecha_evt}T08:00:00",
            duracion_minutos=dur,
            usuario_aplicador_id=USR_LUCAS,
            parametros=params,
            notas=notas_evt,
        )

    # ── HITOS REGULATORIOS ────────────────────────────────────────────────────

    cur.executemany(
        """INSERT OR IGNORE INTO hito_regulatorio
           (id, lote_cultivo_id, tipo_hito, fecha_hito, organismo, resultado, descripcion)
           VALUES (?,?,?,?,?,?,?)""",
        [
            (
                HR_N01_AUTCULT, LC_N01_C1,
                "autorizacion_cultivo", "2024-02-02", "SENASA", "aprobado",
                "Autorización traslado 550 plantines C1-QCBD desde CEIS. Lote N-01.",
            ),
            (
                HR_N01_AUTCOS, LC_N01_C1,
                "autorizacion_cosecha", "2024-12-18", "SENASA", "aprobado",
                "Cosecha lote N-01 C1-QCBD. 505 plantas. 138.87 kg húmedo.",
            ),
            (
                HR_N02_AUTCULT, LC_N02_AR,
                "autorizacion_cultivo", "2025-03-01", "SENASA", "aprobado",
                "Autorización inicio ciclo N-02. Semillas Aromito NISOR SRL.",
            ),
            (
                HR_N02_AUTCOS, LC_N02_AR,
                "autorizacion_cosecha", "2025-06-05", "SENASA", "aprobado",
                "Cosecha lote N-02. 472 plantas Aromito + 28 C1-QCBD. 71.85 kg húmedo total.",
            ),
        ],
    )

    # ── SENSORES ──────────────────────────────────────────────────────────────

    cur.executemany(
        """INSERT OR IGNORE INTO dispositivo_sensor
           (id, sitio_id, zona_id, tipo, modelo, numero_serie,
            fecha_calibracion, intervalo_muestreo_segundos, activo)
           VALUES (?,?,?,?,?,?,?,?,?)""",
        [
            (
                SENSOR_SHT31, SITIO_INTA, ZONA_INV2, "temp_hr",
                "SHT31-D", "SHT31-INV2-001", "2024-01-15", 14400, 1,
            ),
            (
                SENSOR_SCD40, SITIO_INTA, ZONA_INV2, "co2",
                "SCD40", "SCD40-INV2-001", "2024-01-15", 14400, 1,
            ),
            (
                SENSOR_DAVIS, SITIO_INTA, ZONA_EXTERIOR, "temp_hr",
                "Davis Vantage Pro 2", "DVP-EXT-001", "2024-09-01", 21600, 1,
            ),
        ],
    )

    # ── LECTURAS AMBIENTALES ──────────────────────────────────────────────────
    # Budget: ≤1500 filas.  Invernadero cada 48 h, exterior cada 6 h.
    # N-01 (320 d × 48h): 160 timestamps → SHT31 320 + SCD40 160 = 480 filas
    # N-02 ( 82 d × 48h):  41 timestamps → SHT31  82 + SCD40  41 = 123 filas
    # EX-01(111 d ×  6h): 444 timestamps → DAVIS 888              = 888 filas
    # Total: 1491 filas

    tiene_lecturas = cur.execute(
        "SELECT 1 FROM lectura_ambiental WHERE dispositivo_id IN (?,?,?) LIMIT 1",
        (SENSOR_SHT31, SENSOR_SCD40, SENSOR_DAVIS),
    ).fetchone()

    if not tiene_lecturas:

        def _lec(sensor_id, zona_id, dt, metrica, valor, unidad):
            cur.execute(
                """INSERT INTO lectura_ambiental
                   (dispositivo_id, zona_id, timestamp, metrica, valor, unidad, flag_qc)
                   VALUES (?,?,?,?,?,?,?)""",
                (sensor_id, zona_id,
                 dt.strftime("%Y-%m-%dT%H:%M:%S"),
                 metrica, valor, unidad, "ok"),
            )

        def _inv(sensor_sht, sensor_co2, zona_id, dt_inicio, dt_fin, paso_h):
            dt = dt_inicio
            while dt < dt_fin:
                hora = dt.hour
                if 8 <= hora < 20:
                    temp = max(22.0, min(26.0, round(random.gauss(24.0, 1.0), 1)))
                else:
                    temp = max(18.0, min(20.0, round(random.gauss(19.0, 0.7), 1)))
                hr  = max(55.0, min(65.0, round(random.gauss(60.0, 3.0), 1)))
                co2 = max(800.0, min(1200.0, round(random.gauss(1000.0, 80.0), 0)))
                _lec(sensor_sht, zona_id, dt, "temperatura_c", temp, "°C")
                _lec(sensor_sht, zona_id, dt, "hr_pct", hr, "%")
                _lec(sensor_co2, zona_id, dt, "co2_ppm", co2, "ppm")
                dt += timedelta(hours=paso_h)

        # N-01 — invernadero, cada 48 h
        _inv(SENSOR_SHT31, SENSOR_SCD40, ZONA_INV2,
             datetime(2024, 2, 2, 8, 0),
             datetime(2024, 12, 18, 0, 0),
             48)

        # N-02 — invernadero, cada 48 h
        _inv(SENSOR_SHT31, SENSOR_SCD40, ZONA_INV2,
             datetime(2025, 3, 15, 8, 0),
             datetime(2025, 6, 5, 0, 0),
             48)

        # EX-01 — exterior, cada 6 h (estacionalidad Santa Fe oct–ene)
        dt = datetime(2024, 10, 1, 0, 0)
        fin = datetime(2025, 1, 20, 0, 0)
        while dt < fin:
            hora = dt.hour
            if 10 <= hora < 18:
                temp = max(18.0, min(36.0, round(random.gauss(28.0, 2.5), 1)))
            elif hora < 6:
                temp = max(10.0, min(26.0, round(random.gauss(18.0, 2.0), 1)))
            else:
                temp = max(14.0, min(30.0, round(random.gauss(22.0, 2.0), 1)))
            hr = max(60.0, min(75.0, round(random.gauss(67.0, 4.0), 1)))
            _lec(SENSOR_DAVIS, ZONA_EXTERIOR, dt, "temperatura_c", temp, "°C")
            _lec(SENSOR_DAVIS, ZONA_EXTERIOR, dt, "hr_pct", hr, "%")
            dt += timedelta(hours=6)

    # ── MÓDULO SEMILLAS — Aromito ─────────────────────────────────────────────
    # C1-QCBD llegó como plantines (FP_C1QCBD): no genera lote_semilla.

    ig(
        "lote_semilla",
        id=LS_AROMITO,
        cultivar_id=CV_AROMITO,
        fuente_propagacion_id=FP_AROMITO,
        proveedor="NISOR SRL",
        codigo_lote="SEM-NISOR-AROMITO-2025-01",
        fecha_adquisicion="2025-01-15",
        stock_inicial=1000,
        fecha_vencimiento_est="2027-01-15",
        condiciones_almacen="Cámara seca, oscuridad total",
        temperatura_almacen_c=8.0,
        humedad_almacen_pct=38.0,
        estado="activo",
        org_id=ORG_CANNDICO,
        sitio_id=SITIO_INTA,
        notas="Intercambio NISOR SRL: secuenciación genómica + material seco C1-QCBD.",
    )

    # Siembra — 500 semillas → ciclo N-02
    cur.execute(
        """INSERT OR IGNORE INTO movimiento_semilla
           (id, lote_semilla_id, fecha, tipo, cantidad, lote_cultivo_id, usuario_id, motivo)
           VALUES (?,?,?,?,?,?,?,?)""",
        (MS_AR_SIEMBRA, LS_AROMITO, "2025-03-20", "siembra", -500,
         LC_N02_AR, USR_LUCAS, "Siembra ciclo N-02 — Aromito"),
    )

    # Descarte — 28 semillas no germinadas post-siembra
    cur.execute(
        """INSERT OR IGNORE INTO movimiento_semilla
           (id, lote_semilla_id, fecha, tipo, cantidad, lote_cultivo_id, usuario_id, motivo)
           VALUES (?,?,?,?,?,?,?,?)""",
        (MS_AR_DESCARTE, LS_AROMITO, "2025-03-22", "descarte", -28,
         None, USR_LUCAS,
         "Semillas no germinadas o con signos de deterioro post-siembra"),
    )

    # Evento germinación (500 sembradas → 472 germinadas, 94.4%)
    cur.execute(
        """INSERT OR IGNORE INTO evento_germinacion
           (id, movimiento_semilla_id, lote_cultivo_id,
            fecha_siembra, fecha_evaluacion,
            semillas_sembradas, semillas_germinadas, semillas_descartadas,
            dias_germinacion, tasa_germinacion_real, notas, usuario_id)
           VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
        (
            EG_N02_AR, MS_AR_SIEMBRA, LC_N02_AR,
            "2025-03-20", "2025-04-03",
            500, 472, 28,
            7, 0.944,
            "Germinación en invernadero 2. Temperatura 26°C. Tasa real: 94.4%.",
            USR_LUCAS,
        ),
    )

    conn.commit()

    # ── RESUMEN ────────────────────────────────────────────────────────────────

    tablas = [
        "ciclo_cultivo",
        "lote_cultivo",
        "planta",
        "lote_cultivo_planta",
        "lote_cosecha",
        "muestra",
        "resultado_laboratorio",
        "item_resultado_laboratorio",
        "evento_tratamiento",
        "hito_regulatorio",
        "dispositivo_sensor",
        "lectura_ambiental",
        "lote_semilla",
        "movimiento_semilla",
        "evento_germinacion",
    ]
    print("\nDatos operativos Canndico / INTA Oliveros cargados.\n")
    for tabla in tablas:
        n = cur.execute(f"SELECT COUNT(*) FROM {tabla}").fetchone()[0]
        print(f"  {tabla:<35} {n:>5} filas")
    print()

    conn.close()


if __name__ == "__main__":
    main()
