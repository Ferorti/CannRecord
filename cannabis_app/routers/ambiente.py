import json
from fastapi import APIRouter, Request
from fastapi.templating import Jinja2Templates
from base_datos import get_db

router = APIRouter(prefix="/ambiente", tags=["ambiente"])
templates = Jinja2Templates(directory="templates")

# Zona con datos ambientales en el demo
_ZONA_NOMBRE = "Invernadero 2 — Floración"

# Metadatos por métrica para la UI
_META_METRICA = {
    "temperatura_c": {"etiqueta": "Temperatura",     "unidad": "°C"},
    "hr_pct":        {"etiqueta": "Humedad Relativa", "unidad": "%"},
    "vpd_kpa":       {"etiqueta": "VPD",              "unidad": "kPa"},
    "co2_ppm":       {"etiqueta": "CO₂",              "unidad": "ppm"},
}


def _formato_ts(ts: str) -> str:
    """'2024-12-01T08:00:00' → '2024-12-01 08:00'"""
    return ts[:16].replace("T", " ")


@router.get("/")
def dashboard_ambiente(request: Request):
    with get_db() as db:
        # ID de la zona de floración
        zona = db.execute(
            "SELECT id, nombre FROM zona WHERE nombre = ?", (_ZONA_NOMBRE,)
        ).fetchone()

        # Última lectura por métrica
        ultimas_rows = db.execute("""
            SELECT la.metrica, la.valor, la.unidad, la.timestamp
            FROM lectura_ambiental la
            WHERE la.zona_id = ?
              AND la.timestamp = (
                  SELECT MAX(timestamp) FROM lectura_ambiental
                  WHERE zona_id = la.zona_id AND metrica = la.metrica
              )
            GROUP BY la.metrica
        """, (zona["id"],)).fetchall()

        ultima_lectura = {
            r["metrica"]: {"valor": r["valor"], "unidad": r["unidad"], "timestamp": r["timestamp"]}
            for r in ultimas_rows
        }

        # Series completas ordenadas por timestamp
        lecturas_rows = db.execute("""
            SELECT metrica, timestamp, valor
            FROM lectura_ambiental
            WHERE zona_id = ?
            ORDER BY metrica, timestamp ASC
        """, (zona["id"],)).fetchall()

        # Dispositivos activos en la zona
        dispositivos = db.execute("""
            SELECT tipo, modelo, numero_serie, fecha_calibracion
            FROM dispositivo_sensor
            WHERE zona_id = ? AND activo = 1
            ORDER BY tipo
        """, (zona["id"],)).fetchall()

    # Agrupar series por métrica
    series: dict[str, list[dict]] = {m: [] for m in _META_METRICA}
    for r in lecturas_rows:
        m = r["metrica"]
        if m in series:
            series[m].append({"timestamp": _formato_ts(r["timestamp"]), "valor": r["valor"]})

    # Labels compartidos (temperatura tiene un punto por cada timestamp)
    labels = [p["timestamp"] for p in series["temperatura_c"]]

    # ── Gráfico 1: Temperatura + HR (eje doble) ──
    datos_temp_hr = json.dumps({
        "labels": labels,
        "datasets": [
            {
                "label": "Temperatura (°C)",
                "data": [p["valor"] for p in series["temperatura_c"]],
                "borderColor": "#f87171",
                "backgroundColor": "transparent",
                "yAxisID": "y",
                "tension": 0.3,
                "pointRadius": 0,
                "borderWidth": 2,
            },
            {
                "label": "Humedad relativa (%)",
                "data": [p["valor"] for p in series["hr_pct"]],
                "borderColor": "#60a5fa",
                "backgroundColor": "transparent",
                "yAxisID": "y1",
                "tension": 0.3,
                "pointRadius": 0,
                "borderWidth": 2,
            },
        ],
    })

    # ── Gráfico 2: VPD con líneas de referencia como datasets ──
    n = len(labels)
    datos_vpd = json.dumps({
        "labels": labels,
        "datasets": [
            {
                "label": "VPD (kPa)",
                "data": [p["valor"] for p in series["vpd_kpa"]],
                "borderColor": "#c084fc",
                "backgroundColor": "transparent",
                "tension": 0.3,
                "pointRadius": 0,
                "borderWidth": 2,
            },
            {
                "label": "Mín. óptimo (0.8 kPa)",
                "data": [0.8] * n,
                "borderColor": "#fbbf24",
                "borderDash": [6, 4],
                "backgroundColor": "transparent",
                "pointRadius": 0,
                "tension": 0,
                "borderWidth": 1.5,
            },
            {
                "label": "Máx. óptimo (1.4 kPa)",
                "data": [1.4] * n,
                "borderColor": "#fb923c",
                "borderDash": [6, 4],
                "backgroundColor": "transparent",
                "pointRadius": 0,
                "tension": 0,
                "borderWidth": 1.5,
            },
        ],
    })

    # ── Gráfico 3: CO₂ ──
    datos_co2 = json.dumps({
        "labels": labels,
        "datasets": [
            {
                "label": "CO₂ (ppm)",
                "data": [p["valor"] for p in series["co2_ppm"]],
                "borderColor": "#a78bfa",
                "backgroundColor": "rgba(167,139,250,0.08)",
                "tension": 0.3,
                "pointRadius": 0,
                "borderWidth": 2,
                "fill": True,
            },
        ],
    })

    return templates.TemplateResponse(request, "ambiente/dashboard.html", {
        "zona_nombre": zona["nombre"],
        "ultima_lectura": ultima_lectura,
        "datos_temp_hr": datos_temp_hr,
        "datos_vpd": datos_vpd,
        "datos_co2": datos_co2,
        "dispositivos": dispositivos,
        "vpd_sin_datos": len(series["vpd_kpa"]) == 0,
    })
