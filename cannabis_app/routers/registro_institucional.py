from fastapi import APIRouter, Request
from fastapi.templating import Jinja2Templates
from base_datos import get_db

router = APIRouter(prefix="/registro-institucional", tags=["registro-institucional"])
templates = Jinja2Templates(directory="templates")


def _fmt_fecha(s):
    """Convierte 'YYYY-MM-DD...' a 'dd/mm/aaaa'."""
    if not s:
        return "—"
    d = str(s)[:10]
    partes = d.split("-")
    if len(partes) == 3:
        return f"{partes[2]}/{partes[1]}/{partes[0]}"
    return d


@router.get("/")
def lista_institucional(request: Request):
    with get_db() as db:
        hitos_rows = db.execute("""
            SELECT hr.id,
                   hr.tipo_hito,
                   hr.fecha_hito,
                   hr.organismo,
                   hr.numero_expediente,
                   hr.descripcion,
                   hr.hash_contenido AS hash,
                   SUBSTR(hr.fecha_hito, 1, 4) AS anio
            FROM hito_regulatorio hr
            WHERE hr.tipo_hito IN (
                'Convenio', 'Financiamiento', 'Solicitud', 'Autorización',
                'Registro', 'Informe', 'Operativo', 'Logística', 'Laboratorio'
            )
            ORDER BY hr.fecha_hito DESC
        """).fetchall()

    por_anio = {}
    for row in hitos_rows:
        h = dict(row)
        h["fecha_fmt"] = _fmt_fecha(h.get("fecha_hito"))
        anio = h.get("anio") or "Sin fecha"
        if anio not in por_anio:
            por_anio[anio] = []
        por_anio[anio].append(h)

    return templates.TemplateResponse(request, "registro_institucional/lista.html", {
        "por_anio": por_anio,
    })
