from fastapi import APIRouter, Request, HTTPException
from fastapi.templating import Jinja2Templates
from base_datos import get_db

router = APIRouter(prefix="/lotes", tags=["lotes"])
templates = Jinja2Templates(directory="templates")


@router.get("/")
def lista_lotes(request: Request):
    with get_db() as db:
        lotes = db.execute("""
            SELECT
                lc.id,
                lc.nombre,
                lc.cantidad_plantas,
                lc.fecha_cosecha_planificada,
                lc.fecha_cosecha_real,
                cc.nombre  AS ciclo_nombre,
                cc.estado  AS ciclo_estado,
                cv.nombre_canonico AS cultivar,
                lcos.id    AS lote_cosecha_id
            FROM lote_cultivo lc
            JOIN ciclo_cultivo cc  ON cc.id  = lc.ciclo_cultivo_id
            JOIN cultivar cv       ON cv.id  = cc.cultivar_id
            LEFT JOIN lote_cosecha lcos ON lcos.lote_cultivo_id = lc.id
            ORDER BY lc.fecha_cosecha_planificada
        """).fetchall()

    return templates.TemplateResponse(request, "lotes/lista.html", {
        "lotes": lotes,
    })


@router.get("/{lote_id}/trazabilidad")
def trazabilidad_lote(request: Request, lote_id: str):
    with get_db() as db:
        # Lote + ciclo + sitio + cultivar en una sola query
        lote = db.execute("""
            SELECT
                lc.id, lc.nombre, lc.cantidad_plantas,
                lc.fecha_cosecha_planificada, lc.fecha_cosecha_real, lc.notas,
                cc.nombre  AS ciclo_nombre,
                cc.estado  AS ciclo_estado,
                cc.fecha_inicio AS ciclo_fecha_inicio,
                cc.fecha_fin    AS ciclo_fecha_fin,
                cv.id           AS cultivar_id,
                cv.nombre_canonico AS cultivar,
                s.nombre        AS sitio
            FROM lote_cultivo lc
            JOIN ciclo_cultivo cc ON cc.id  = lc.ciclo_cultivo_id
            JOIN cultivar cv      ON cv.id  = cc.cultivar_id
            JOIN sitio s          ON s.id   = cc.sitio_id
            WHERE lc.id = ?
        """, (lote_id,)).fetchone()

        if lote is None:
            raise HTTPException(status_code=404, detail="Lote no encontrado")

        # Fuente de propagación: primera asociada al cultivar del ciclo
        fuente = db.execute("""
            SELECT tipo, proveedor, fecha_adquisicion, codigo_lote, condiciones_almacen
            FROM fuente_propagacion
            WHERE cultivar_id = ?
            ORDER BY fecha_adquisicion
            LIMIT 1
        """, (lote["cultivar_id"],)).fetchone()

        # Plantas del lote con zona
        plantas = db.execute("""
            SELECT
                p.codigo_tag, p.estado, p.etapa_fenologica, p.fecha_plantacion,
                z.nombre AS zona,
                lcp.fecha_ingreso, lcp.fecha_egreso
            FROM lote_cultivo_planta lcp
            JOIN planta p ON p.id  = lcp.planta_id
            JOIN zona z   ON z.id  = p.zona_id
            WHERE lcp.lote_cultivo_id = ?
            ORDER BY p.estado ASC, p.codigo_tag ASC
        """, (lote_id,)).fetchall()

        # Lote de cosecha (puede no existir)
        cosecha = db.execute("""
            SELECT id, fecha_cosecha, peso_fresco_kg, peso_seco_kg,
                   humedad_pct, peso_trim_kg, metodo_cosecha, notas
            FROM lote_cosecha
            WHERE lote_cultivo_id = ?
        """, (lote_id,)).fetchone()

        # Muestras + resultados + analitos (solo si hay cosecha)
        muestras = []
        if cosecha:
            muestras_rows = db.execute("""
                SELECT id, codigo_laboratorio, tipo_tejido, estado, fecha_recoleccion
                FROM muestra
                WHERE lote_cosecha_id = ?
                ORDER BY fecha_recoleccion, codigo_laboratorio
            """, (cosecha["id"],)).fetchall()

            for m in muestras_rows:
                resultado = db.execute("""
                    SELECT id, nombre_laboratorio, metodo, fecha_analisis, estado
                    FROM resultado_laboratorio
                    WHERE muestra_id = ?
                    LIMIT 1
                """, (m["id"],)).fetchone()

                items = []
                if resultado:
                    items = db.execute("""
                        SELECT nombre_analito, categoria_analito, valor, unidad, flag_qc
                        FROM item_resultado_laboratorio
                        WHERE resultado_lab_id = ?
                        ORDER BY categoria_analito, valor DESC
                    """, (resultado["id"],)).fetchall()

                muestras.append({
                    "muestra": m,
                    "resultado": resultado,
                    "analitos": items,
                })

    return templates.TemplateResponse(request, "lotes/trazabilidad.html", {
        "lote": lote,
        "fuente": fuente,
        "plantas": plantas,
        "cosecha": cosecha,
        "muestras": muestras,
    })
