from fastapi import APIRouter, Request, HTTPException
from fastapi.templating import Jinja2Templates
from base_datos import get_db

router = APIRouter(prefix="/cultivares", tags=["cultivares"])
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
            ORDER BY c.nombre_canonico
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

    return templates.TemplateResponse(request, "cultivares/detalle.html", {
        "cultivar": cultivar,
        "quimiotipos": quimiotipos,
        "aliases": aliases,
        "plantas": plantas,
    })
