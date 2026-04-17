import os

from fastapi import APIRouter, Request
from fastapi.responses import FileResponse
from fastapi.templating import Jinja2Templates

from base_datos import get_db

router = APIRouter(prefix="/reportes", tags=["reportes"])
templates = Jinja2Templates(directory="templates")

_PDF_SAR1053 = os.path.join(os.path.dirname(__file__), "..", "static", "informe_sar1053.pdf")


@router.get("/")
def lista_reportes(request: Request):
    with get_db() as db:
        variedades = db.execute("""
            SELECT c.id, c.nombre_canonico, o.nombre AS org_nombre,
                   COUNT(DISTINCT p.id) AS total_plantas
            FROM cultivar c
            JOIN organizacion o ON o.id = c.org_id
            LEFT JOIN fuente_propagacion fp ON fp.cultivar_id = c.id
            LEFT JOIN planta p              ON p.fuente_propagacion_id = fp.id
            GROUP BY c.id
            ORDER BY c.nombre_canonico
        """).fetchall()

        lotes_cosechados = db.execute("""
            SELECT lc.id, lc.nombre AS lote_nombre,
                   cv.nombre_canonico AS variedad,
                   lcos.fecha_cosecha, lcos.peso_seco_kg
            FROM lote_cultivo lc
            JOIN ciclo_cultivo cc  ON cc.id   = lc.ciclo_cultivo_id
            JOIN cultivar cv       ON cv.id   = cc.cultivar_id
            JOIN lote_cosecha lcos ON lcos.lote_cultivo_id = lc.id
            WHERE lc.fecha_cosecha_real IS NOT NULL
            ORDER BY lcos.fecha_cosecha DESC
        """).fetchall()

    return templates.TemplateResponse(request, "reportes/lista.html", {
        "variedades": variedades,
        "lotes_cosechados": lotes_cosechados,
    })


@router.get("/variedad/{variedad_id}")
def reporte_variedad(variedad_id: str):
    return FileResponse(
        path=_PDF_SAR1053,
        media_type="application/pdf",
        filename="informe_sar1053.pdf",
    )
