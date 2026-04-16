from fastapi import APIRouter, Request, HTTPException
from fastapi.templating import Jinja2Templates
from base_datos import get_db

router = APIRouter(prefix="/variedades", tags=["cultivares"])
templates = Jinja2Templates(directory="templates")


@router.get("/")
def lista_cultivares(request: Request):
    with get_db() as db:
        cultivares = db.execute("""
            SELECT
                c.id,
                c.nombre_canonico,
                c.nombre_criador,
                c.notas,
                (
                    SELECT COUNT(DISTINCT p.id)
                    FROM fuente_propagacion fp
                    JOIN planta p ON p.fuente_propagacion_id = fp.id
                    WHERE fp.cultivar_id = c.id
                ) as total_plantas,
                (
                    SELECT COUNT(DISTINCT p.id)
                    FROM fuente_propagacion fp
                    JOIN planta p ON p.fuente_propagacion_id = fp.id
                    WHERE fp.cultivar_id = c.id AND p.estado = 'activa'
                ) as plantas_activas
            FROM cultivar c
            ORDER BY total_plantas DESC, c.nombre_canonico
        """).fetchall()

        # Quimiotipos agrupados por cultivar para los badges
        quimiotipos_rows = db.execute("""
            SELECT cultivar_id, quimiotipo
            FROM quimiotipo_cultivar
            ORDER BY quimiotipo
        """).fetchall()

    # Indexar quimiotipos por cultivar_id (valores únicos)
    quimiotipos_por_cultivar = {}
    for q in quimiotipos_rows:
        cid = q["cultivar_id"]
        quimiotipo = q["quimiotipo"]
        if cid not in quimiotipos_por_cultivar:
            quimiotipos_por_cultivar[cid] = []
        if quimiotipo not in quimiotipos_por_cultivar[cid]:
            quimiotipos_por_cultivar[cid].append(quimiotipo)

    return templates.TemplateResponse(request, "cultivares/lista.html", {
        "cultivares": cultivares,
        "quimiotipos_por_cultivar": quimiotipos_por_cultivar,
    })


@router.get("/{cultivar_id}")
def detalle_cultivar(request: Request, cultivar_id: str):
    with get_db() as db:
        cultivar = db.execute(
            "SELECT * FROM cultivar WHERE id = ?", (cultivar_id,)
        ).fetchone()

        if cultivar is None:
            raise HTTPException(status_code=404, detail="Cultivar no encontrado")

        quimiotipos = db.execute("""
            SELECT quimiotipo, thc_pct_min, thc_pct_max, cbd_pct_min, cbd_pct_max, notas
            FROM quimiotipo_cultivar
            WHERE cultivar_id = ?
            ORDER BY quimiotipo
        """, (cultivar_id,)).fetchall()

        aliases = db.execute("""
            SELECT alias, fuente
            FROM alias_cultivar
            WHERE cultivar_id = ?
            ORDER BY fuente, alias
        """, (cultivar_id,)).fetchall()

        plantas = db.execute("""
            SELECT
                p.codigo_tag,
                p.estado,
                p.etapa_fenologica,
                p.fecha_plantacion,
                z.nombre as zona
            FROM planta p
            JOIN zona z ON z.id = p.zona_id
            JOIN fuente_propagacion fp ON fp.id = p.fuente_propagacion_id
            WHERE fp.cultivar_id = ?
            ORDER BY p.estado ASC, p.codigo_tag ASC
        """, (cultivar_id,)).fetchall()

        lotes = db.execute("""
            SELECT
                lc.id,
                lc.nombre,
                cc.nombre AS ciclo_nombre,
                lc.fecha_cosecha_planificada,
                lc.fecha_cosecha_real,
                COUNT(DISTINCT lcp.planta_id) AS cantidad_plantas
            FROM lote_cultivo lc
            JOIN ciclo_cultivo cc ON cc.id = lc.ciclo_cultivo_id
            LEFT JOIN lote_cultivo_planta lcp ON lcp.lote_cultivo_id = lc.id
            WHERE cc.cultivar_id = ?
            GROUP BY lc.id
            ORDER BY lc.fecha_cosecha_planificada
        """, (cultivar_id,)).fetchall()

        resultados_lab_rows = db.execute("""
            SELECT
                m.id AS muestra_id,
                m.codigo_laboratorio,
                m.fecha_recoleccion,
                rl.id AS resultado_id,
                rl.nombre_laboratorio,
                rl.metodo,
                rl.fecha_analisis,
                rl.estado AS resultado_estado
            FROM muestra m
            JOIN resultado_laboratorio rl ON rl.muestra_id = m.id
            WHERE m.planta_id IN (
                SELECT p.id FROM planta p
                JOIN fuente_propagacion fp ON fp.id = p.fuente_propagacion_id
                WHERE fp.cultivar_id = ?
            )
            UNION
            SELECT
                m.id AS muestra_id,
                m.codigo_laboratorio,
                m.fecha_recoleccion,
                rl.id AS resultado_id,
                rl.nombre_laboratorio,
                rl.metodo,
                rl.fecha_analisis,
                rl.estado AS resultado_estado
            FROM muestra m
            JOIN resultado_laboratorio rl ON rl.muestra_id = m.id
            JOIN lote_cosecha lcos ON lcos.id = m.lote_cosecha_id
            JOIN lote_cultivo lc ON lc.id = lcos.lote_cultivo_id
            JOIN ciclo_cultivo cc ON cc.id = lc.ciclo_cultivo_id
            WHERE cc.cultivar_id = ?
            ORDER BY fecha_analisis
        """, (cultivar_id, cultivar_id)).fetchall()

        resultados_lab = []
        for r in resultados_lab_rows:
            thc = db.execute("""
                SELECT valor, unidad FROM item_resultado_laboratorio
                WHERE resultado_lab_id = ?
                  AND UPPER(nombre_analito) LIKE '%THC%'
                  AND categoria_analito = 'canabinoide'
                ORDER BY UPPER(nombre_analito) LIMIT 1
            """, (r["resultado_id"],)).fetchone()
            cbd = db.execute("""
                SELECT valor, unidad FROM item_resultado_laboratorio
                WHERE resultado_lab_id = ?
                  AND UPPER(nombre_analito) LIKE '%CBD%'
                  AND categoria_analito = 'canabinoide'
                ORDER BY UPPER(nombre_analito) LIMIT 1
            """, (r["resultado_id"],)).fetchone()
            resultados_lab.append({
                "muestra_id": r["muestra_id"],
                "codigo_laboratorio": r["codigo_laboratorio"],
                "fecha_recoleccion": r["fecha_recoleccion"],
                "resultado_id": r["resultado_id"],
                "nombre_laboratorio": r["nombre_laboratorio"],
                "metodo": r["metodo"],
                "fecha_analisis": r["fecha_analisis"],
                "resultado_estado": r["resultado_estado"],
                "thc": thc,
                "cbd": cbd,
            })

        analisis_genomicos = db.execute("""
            SELECT
                p.codigo_tag,
                m.id AS muestra_id,
                ag.id AS analisis_id,
                ag.secuenciador,
                ag.fecha_analisis,
                rq.quimiotipo_inferido,
                rd.heterocigosidad_pct,
                rd.total_variantes
            FROM analisis_genomico ag
            JOIN muestra m ON m.id = ag.muestra_id
            JOIN planta p ON p.id = m.planta_id
            JOIN fuente_propagacion fp ON fp.id = p.fuente_propagacion_id
            LEFT JOIN resultado_quimiotipo_genomico rq ON rq.analisis_id = ag.id
            LEFT JOIN resultado_diversidad rd ON rd.analisis_id = ag.id
            WHERE fp.cultivar_id = ?
            ORDER BY ag.fecha_analisis
        """, (cultivar_id,)).fetchall()

    return templates.TemplateResponse(request, "cultivares/detalle.html", {
        "cultivar": cultivar,
        "quimiotipos": quimiotipos,
        "aliases": aliases,
        "plantas": plantas,
        "lotes": lotes,
        "resultados_lab": resultados_lab,
        "analisis_genomicos": analisis_genomicos,
    })
