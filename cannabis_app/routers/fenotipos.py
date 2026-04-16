from fastapi import APIRouter, Request, HTTPException
from fastapi.templating import Jinja2Templates
from base_datos import get_db

router = APIRouter(prefix="/fenotipos", tags=["fenotipos"])
templates = Jinja2Templates(directory="templates")


@router.get("/")
def lista_fenotipos(request: Request):
    with get_db() as db:
        filas = db.execute("""
            SELECT p.id, p.codigo_tag, c.nombre_canonico AS variedad,
                   z.nombre AS zona, p.estado,
                   COUNT(DISTINCT of_.id) AS total_observaciones,
                   MAX(of_.fecha_observacion) AS ultima_observacion
            FROM planta p
            JOIN fuente_propagacion fp ON fp.id = p.fuente_propagacion_id
            JOIN cultivar c             ON c.id  = fp.cultivar_id
            JOIN zona z                 ON z.id  = p.zona_id
            LEFT JOIN observacion_fenotipica of_ ON of_.planta_id = p.id
            WHERE of_.id IS NOT NULL
            GROUP BY p.id
            ORDER BY c.nombre_canonico, p.codigo_tag
        """).fetchall()

    # Agrupar por variedad para el template
    grupos = {}
    for f in filas:
        v = f["variedad"]
        if v not in grupos:
            grupos[v] = []
        grupos[v].append(f)

    return templates.TemplateResponse(request, "fenotipos/lista.html", {
        "grupos": grupos,
    })


@router.get("/{planta_id}")
def detalle_fenotipico(request: Request, planta_id: str):
    with get_db() as db:
        planta = db.execute("""
            SELECT p.id, p.codigo_tag, p.estado, p.etapa_fenologica,
                   c.nombre_canonico AS variedad,
                   z.nombre AS zona
            FROM planta p
            JOIN fuente_propagacion fp ON fp.id = p.fuente_propagacion_id
            JOIN cultivar c             ON c.id  = fp.cultivar_id
            JOIN zona z                 ON z.id  = p.zona_id
            WHERE p.id = ?
        """, (planta_id,)).fetchone()

        if planta is None:
            raise HTTPException(status_code=404, detail="Planta no encontrada")

        observaciones = db.execute("""
            SELECT rasgo, valor_numerico, valor_categorico, unidad,
                   fecha_observacion, etapa_fenologica, categoria, notas
            FROM observacion_fenotipica
            WHERE planta_id = ?
            ORDER BY categoria, fecha_observacion DESC, rasgo
        """, (planta_id,)).fetchall()

    # Agrupar por categoría
    por_categoria = {"morfologica": [], "fenologica": [], "productiva": [], "sanitaria": []}
    for obs in observaciones:
        cat = obs["categoria"]
        if cat in por_categoria:
            por_categoria[cat].append(obs)

    # Valores clave para el card resumen (último valor numérico del rasgo)
    def ultimo_valor(rasgo):
        for obs in observaciones:
            if obs["rasgo"] == rasgo and obs["valor_numerico"] is not None:
                return obs["valor_numerico"], obs["unidad"]
        for obs in observaciones:
            if obs["rasgo"] == rasgo and obs["valor_categorico"] is not None:
                return obs["valor_categorico"], obs["unidad"]
        return None, None

    altura, u_altura         = ultimo_valor("altura_planta_cm")
    rendimiento, u_rend      = ultimo_valor("rendimiento_flor_g")
    dias_floracion, _        = ultimo_valor("dias_a_floracion")
    tricomas, _              = ultimo_valor("densidad_tricomas")

    return templates.TemplateResponse(request, "fenotipos/detalle.html", {
        "planta": planta,
        "por_categoria": por_categoria,
        "altura": altura,
        "u_altura": u_altura,
        "rendimiento": rendimiento,
        "u_rend": u_rend,
        "dias_floracion": dias_floracion,
        "tricomas": tricomas,
    })
