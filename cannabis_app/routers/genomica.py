from fastapi import APIRouter, Request, HTTPException
from fastapi.templating import Jinja2Templates
from base_datos import get_db

router = APIRouter(prefix="/genetica-varietal", tags=["genetica-varietal"])
templates = Jinja2Templates(directory="templates")


@router.get("/")
def lista_analisis(request: Request):
    with get_db() as db:
        analisis = db.execute("""
            SELECT
                ag.id,
                ag.muestra_id,
                ag.fecha_analisis,
                ag.tipo_analisis,
                ag.cobertura_promedio,
                m.codigo_laboratorio,
                p.codigo_tag,
                c.nombre_canonico as variedad,
                rq.quimiotipo_inferido
            FROM analisis_genomico ag
            JOIN muestra m ON m.id = ag.muestra_id
            LEFT JOIN planta p ON p.id = m.planta_id
            LEFT JOIN fuente_propagacion fp ON fp.id = p.fuente_propagacion_id
            LEFT JOIN cultivar c ON c.id = fp.cultivar_id
            LEFT JOIN resultado_quimiotipo_genomico rq ON rq.analisis_id = ag.id
            ORDER BY ag.fecha_analisis DESC
        """).fetchall()
    return templates.TemplateResponse(request, "genomica/lista.html", {
        "analisis": analisis,
    })


@router.get("/{muestra_id}")
def detalle_genomico(request: Request, muestra_id: str):
    with get_db() as db:
        # Buscar análisis por muestra_id
        analisis = db.execute("""
            SELECT
                ag.*,
                m.codigo_laboratorio,
                p.codigo_tag,
                c.nombre_canonico as variedad,
                c.nombre_criador
            FROM analisis_genomico ag
            JOIN muestra m ON m.id = ag.muestra_id
            LEFT JOIN planta p ON p.id = m.planta_id
            LEFT JOIN fuente_propagacion fp ON fp.id = p.fuente_propagacion_id
            LEFT JOIN cultivar c ON c.id = fp.cultivar_id
            WHERE ag.muestra_id = ?
        """, (muestra_id,)).fetchone()

        if analisis is None:
            raise HTTPException(status_code=404, detail="Análisis genómico no encontrado")

        ag_id = analisis["id"]

        resultado_sexo = db.execute(
            "SELECT * FROM resultado_sexo WHERE analisis_id = ?", (ag_id,)
        ).fetchone()

        resultado_quimiotipo = db.execute(
            "SELECT * FROM resultado_quimiotipo_genomico WHERE analisis_id = ?", (ag_id,)
        ).fetchone()

        resultado_diversidad = db.execute(
            "SELECT * FROM resultado_diversidad WHERE analisis_id = ?", (ag_id,)
        ).fetchone()

        cobertura_genes = db.execute("""
            SELECT nombre_gen, gen_id, contig, posicion_inicio, posicion_fin,
                   strand, cobertura_promedio, presente
            FROM cobertura_gen
            WHERE analisis_id = ?
            ORDER BY presente DESC, nombre_gen ASC
        """, (ag_id,)).fetchall()

        variantes = db.execute("""
            SELECT nombre_gen, gen_id, contig, posicion, cambio_nucleotido,
                   cambio_proteina, tipo_variante, impacto
            FROM variante_gen_interes
            WHERE analisis_id = ?
            ORDER BY nombre_gen ASC, posicion ASC
        """, (ag_id,)).fetchall()

        # Agrupar variantes por gen
        variantes_por_gen = {}
        for v in variantes:
            gen = v["nombre_gen"]
            if gen not in variantes_por_gen:
                variantes_por_gen[gen] = []
            variantes_por_gen[gen].append(v)

        similitud = db.execute(
            "SELECT * FROM resultado_similitud_genomica WHERE analisis_id = ?", (ag_id,)
        ).fetchone()

    return templates.TemplateResponse(request, "genomica/detalle.html", {
        "analisis": analisis,
        "resultado_sexo": resultado_sexo,
        "resultado_quimiotipo": resultado_quimiotipo,
        "resultado_diversidad": resultado_diversidad,
        "cobertura_genes": cobertura_genes,
        "variantes_por_gen": variantes_por_gen,
        "similitud": similitud,
    })
