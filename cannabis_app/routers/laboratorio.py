import json
from collections import defaultdict
from fastapi import APIRouter, Request
from fastapi.templating import Jinja2Templates
from base_datos import get_db

router = APIRouter(prefix="/perfiles-metabolicos", tags=["perfiles-metabolicos"])
templates = Jinja2Templates(directory="templates")

# Colores fijos por nombre de lote para los gráficos
_COLORES_LOTE = {
    "Lote A — Pampa CBD":   "#4ade80",
    "Lote A — Norte Kush":  "#60a5fa",
}
_COLOR_FALLBACK = ["#f472b6", "#fb923c", "#a78bfa", "#34d399"]


def _color_lote(nombre: str, indice: int) -> str:
    return _COLORES_LOTE.get(nombre, _COLOR_FALLBACK[indice % len(_COLOR_FALLBACK)])


def _construir_datos_grafico(filas, unidad_filtro: str | None = None) -> str:
    """
    Recibe filas con columnas lote_nombre, nombre_analito, valor, unidad.
    Agrupa por lote y analito, promedia los valores (hay una fila por muestra),
    y devuelve un JSON serializado para Chart.js.
    Si unidad_filtro se especifica, solo incluye filas con esa unidad.
    """
    # Acumular: {lote_nombre: {analito: [valores]}}
    acum: dict[str, dict[str, list[float]]] = defaultdict(lambda: defaultdict(list))
    for f in filas:
        if unidad_filtro and f["unidad"] != unidad_filtro:
            continue
        acum[f["lote_nombre"]][f["nombre_analito"]].append(f["valor"])

    if not acum:
        return json.dumps({"labels": [], "datasets": []})

    # Orden de lotes estable
    lotes_ordenados = sorted(acum.keys())
    # Unión de todos los analitos encontrados (orden alfabético)
    todos_analitos = sorted({a for lote_data in acum.values() for a in lote_data})

    datasets = []
    for idx, lote_nombre in enumerate(lotes_ordenados):
        analito_dict = acum[lote_nombre]
        datos = []
        for analito in todos_analitos:
            vals = analito_dict.get(analito, [])
            promedio = round(sum(vals) / len(vals), 3) if vals else None
            datos.append(promedio)
        datasets.append({
            "label": lote_nombre,
            "data": datos,
            "backgroundColor": _color_lote(lote_nombre, idx),
            "borderRadius": 4,
        })

    return json.dumps({"labels": todos_analitos, "datasets": datasets})


@router.get("/perfil")
def perfil_analitico(request: Request):
    with get_db() as db:
        # Lotes cosechados (para referencia en la UI)
        lotes = db.execute("""
            SELECT lc.id, lc.nombre, cv.nombre_canonico AS cultivar
            FROM lote_cultivo lc
            JOIN ciclo_cultivo cc ON cc.id = lc.ciclo_cultivo_id
            JOIN cultivar cv      ON cv.id = cc.cultivar_id
            WHERE lc.fecha_cosecha_real IS NOT NULL
            ORDER BY lc.fecha_cosecha_real
        """).fetchall()

        # Muestras con info de lote y resultado (tabla de resumen)
        muestras = db.execute("""
            SELECT
                m.codigo_laboratorio,
                m.tipo_tejido,
                m.estado,
                m.fecha_recoleccion,
                rl.nombre_laboratorio,
                rl.fecha_analisis,
                lc.nombre  AS lote_nombre,
                cv.nombre_canonico AS cultivar
            FROM muestra m
            LEFT JOIN resultado_laboratorio rl ON rl.muestra_id   = m.id
            LEFT JOIN lote_cosecha lcos        ON lcos.id         = m.lote_cosecha_id
            LEFT JOIN lote_cultivo lc          ON lc.id           = lcos.lote_cultivo_id
            LEFT JOIN ciclo_cultivo cc         ON cc.id           = lc.ciclo_cultivo_id
            LEFT JOIN cultivar cv              ON cv.id           = cc.cultivar_id
            ORDER BY m.fecha_recoleccion
        """).fetchall()

        # Todos los analitos de lotes cosechados (para gráficos)
        analitos_rows = db.execute("""
            SELECT
                ir.nombre_analito,
                ir.categoria_analito,
                ir.valor,
                ir.unidad,
                lc.nombre AS lote_nombre
            FROM item_resultado_laboratorio ir
            JOIN resultado_laboratorio rl ON rl.id   = ir.resultado_lab_id
            JOIN muestra m               ON m.id    = rl.muestra_id
            JOIN lote_cosecha lcos       ON lcos.id = m.lote_cosecha_id
            JOIN lote_cultivo lc         ON lc.id   = lcos.lote_cultivo_id
            ORDER BY ir.categoria_analito, lc.nombre, ir.nombre_analito
        """).fetchall()

    # Separar cannabinoides y terpenos
    canabinoides_filas = [r for r in analitos_rows if r["categoria_analito"] == "canabinoide"]
    terpenos_filas     = [r for r in analitos_rows if r["categoria_analito"] == "terpeno"]

    # Gráfico de cannabinoides: solo %m/m para escala homogénea
    # THCA/CBDA están en mg/g y no son graficables en el mismo eje
    datos_cannabinoides = _construir_datos_grafico(canabinoides_filas, unidad_filtro="%m/m")

    # Gráfico de terpenos: todos están en %m/m
    datos_terpenos = _construir_datos_grafico(terpenos_filas, unidad_filtro="%m/m")

    # Tabla de cannabinoides en mg/g (THCA, CBDA) — datos separados para mostrar en tabla
    canabinoides_mgpg = [r for r in canabinoides_filas if r["unidad"] == "mg/g"]
    acum_mgpg: dict[tuple, list[float]] = defaultdict(list)
    for r in canabinoides_mgpg:
        acum_mgpg[(r["lote_nombre"], r["nombre_analito"])].append(r["valor"])
    tabla_mgpg = [
        {"lote_nombre": k[0], "nombre_analito": k[1], "valor": round(sum(v) / len(v), 2), "unidad": "mg/g"}
        for k, v in sorted(acum_mgpg.items())
    ]

    return templates.TemplateResponse(request, "laboratorio/perfil_analitico.html", {
        "lotes": lotes,
        "muestras": muestras,
        "datos_cannabinoides": datos_cannabinoides,
        "datos_terpenos": datos_terpenos,
        "tabla_mgpg": tabla_mgpg,
    })
