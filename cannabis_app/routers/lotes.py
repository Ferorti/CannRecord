from fastapi import APIRouter, Request, HTTPException
from fastapi.templating import Jinja2Templates
from base_datos import get_db

router = APIRouter(prefix="/trazabilidad", tags=["trazabilidad"])
templates = Jinja2Templates(directory="templates")


@router.get("/")
def lista_lotes(request: Request):
    with get_db() as db:
        lotes_cultivo = db.execute("""
            SELECT
                lc.id,
                lc.nombre,
                lc.cantidad_plantas,
                lc.fecha_cosecha_planificada,
                lc.fecha_cosecha_real,
                cc.nombre  AS ciclo_nombre,
                cc.estado  AS ciclo_estado,
                cv.nombre_canonico AS cultivar,
                s.nombre   AS sitio,
                o.nombre   AS organizacion,
                lcos.id    AS lote_cosecha_id
            FROM lote_cultivo lc
            JOIN ciclo_cultivo cc  ON cc.id  = lc.ciclo_cultivo_id
            JOIN cultivar cv       ON cv.id  = cc.cultivar_id
            JOIN sitio s           ON s.id   = cc.sitio_id
            JOIN organizacion o    ON o.id   = s.org_id
            LEFT JOIN lote_cosecha lcos ON lcos.lote_cultivo_id = lc.id
            ORDER BY lc.fecha_cosecha_planificada
        """).fetchall()

        lotes_cosecha = db.execute("""
            SELECT
                lc.id,
                lc.fecha_cosecha,
                lc.peso_fresco_kg,
                lc.peso_seco_kg,
                lc.humedad_pct,
                lc.peso_trim_kg,
                lc.metodo_cosecha,
                lc.notas,
                lcu.nombre          AS lote_nombre,
                s.nombre            AS sitio_nombre,
                o.nombre            AS org_nombre,
                cv.nombre_canonico  AS variedad_nombre
            FROM lote_cosecha lc
            JOIN lote_cultivo lcu   ON lcu.id  = lc.lote_cultivo_id
            JOIN ciclo_cultivo cc   ON cc.id   = lcu.ciclo_cultivo_id
            JOIN sitio s            ON s.id    = cc.sitio_id
            JOIN organizacion o     ON o.id    = s.org_id
            JOIN cultivar cv        ON cv.id   = cc.cultivar_id
            ORDER BY lc.fecha_cosecha DESC
        """).fetchall()

        lotes_semilla = db.execute("""
            SELECT ls.id, ls.codigo_lote, ls.fecha_adquisicion,
                   ls.stock_inicial, ls.fecha_vencimiento_est, ls.estado,
                   c.nombre_canonico AS variedad,
                   o.nombre AS organizacion,
                   ls.stock_inicial + COALESCE((
                       SELECT SUM(cantidad)
                       FROM movimiento_semilla
                       WHERE lote_semilla_id = ls.id
                   ), 0) AS stock_actual,
                   (
                       SELECT COUNT(*)
                       FROM evento_germinacion eg
                       JOIN movimiento_semilla ms ON ms.id = eg.movimiento_semilla_id
                       WHERE ms.lote_semilla_id = ls.id
                   ) AS eventos_germinacion
            FROM lote_semilla ls
            JOIN cultivar c ON c.id = ls.cultivar_id
            JOIN organizacion o ON o.id = ls.org_id
            ORDER BY c.nombre_canonico
        """).fetchall()

    return templates.TemplateResponse(request, "lotes/lista.html", {
        "lotes_cultivo": lotes_cultivo,
        "lotes_cosecha": lotes_cosecha,
        "lotes_semilla": lotes_semilla,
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
                p.id, p.codigo_tag, p.estado, p.etapa_fenologica, p.fecha_plantacion,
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

        # Plantas del lote con resultado de laboratorio validado
        plantas_con_lab = set(
            row["id"] for row in db.execute("""
                SELECT DISTINCT p.id
                FROM planta p
                JOIN muestra m ON m.planta_id = p.id
                JOIN resultado_laboratorio rl ON rl.muestra_id = m.id
                WHERE rl.estado = 'validado'
                  AND p.id IN (
                      SELECT planta_id FROM lote_cultivo_planta
                      WHERE lote_cultivo_id = ?
                  )
            """, (lote_id,)).fetchall()
        )

        # Plantas del lote con análisis genómico (planta_id → muestra_id)
        plantas_con_genomica = {
            row["id"]: row["muestra_id"]
            for row in db.execute("""
                SELECT DISTINCT p.id, m.id AS muestra_id
                FROM planta p
                JOIN muestra m ON m.planta_id = p.id
                JOIN analisis_genomico ag ON ag.muestra_id = m.id
                WHERE p.id IN (
                    SELECT planta_id FROM lote_cultivo_planta
                    WHERE lote_cultivo_id = ?
                )
            """, (lote_id,)).fetchall()
        }

        # Hitos regulatorios del lote (por lote directo o por su ciclo)
        hitos_lote = db.execute("""
            SELECT tipo_hito, fecha_hito, organismo,
                   numero_expediente, resultado, descripcion
            FROM hito_regulatorio
            WHERE lote_cultivo_id = ?
               OR ciclo_cultivo_id IN (
                   SELECT ciclo_cultivo_id FROM lote_cultivo WHERE id = ?
               )
            ORDER BY fecha_hito DESC
        """, (lote_id, lote_id)).fetchall()

    return templates.TemplateResponse(request, "lotes/trazabilidad.html", {
        "lote": lote,
        "fuente": fuente,
        "plantas": plantas,
        "cosecha": cosecha,
        "muestras": muestras,
        "plantas_con_lab": plantas_con_lab,
        "plantas_con_genomica": plantas_con_genomica,
        "hitos_lote": hitos_lote,
    })


@router.get("/semillas/{semilla_id}")
def detalle_semilla(request: Request, semilla_id: str):
    with get_db() as db:
        lote = db.execute("""
            SELECT ls.*, c.nombre_canonico AS variedad, o.nombre AS org_nombre
            FROM lote_semilla ls
            JOIN cultivar c ON c.id = ls.cultivar_id
            JOIN organizacion o ON o.id = ls.org_id
            WHERE ls.id = ?
        """, (semilla_id,)).fetchone()

        if lote is None:
            raise HTTPException(status_code=404, detail="Lote de semilla no encontrado")

        stock_row = db.execute("""
            SELECT ls.stock_inicial + COALESCE(SUM(m.cantidad), 0) AS stock_actual
            FROM lote_semilla ls
            LEFT JOIN movimiento_semilla m ON m.lote_semilla_id = ls.id
            WHERE ls.id = ?
            GROUP BY ls.id
        """, (semilla_id,)).fetchone()
        stock_actual = stock_row["stock_actual"] if stock_row else lote["stock_inicial"]

        movimientos = db.execute("""
            SELECT m.id, m.fecha, m.tipo, m.cantidad, m.motivo, m.notas,
                   m.lote_cultivo_id,
                   u.nombre AS usuario_nombre,
                   lc.nombre AS lote_cultivo_nombre
            FROM movimiento_semilla m
            LEFT JOIN usuario u ON u.id = m.usuario_id
            LEFT JOIN lote_cultivo lc ON lc.id = m.lote_cultivo_id
            WHERE m.lote_semilla_id = ?
            ORDER BY m.fecha ASC
        """, (semilla_id,)).fetchall()

        germinaciones = db.execute("""
            SELECT eg.fecha_siembra, eg.fecha_evaluacion,
                   eg.semillas_sembradas, eg.semillas_germinadas,
                   eg.semillas_descartadas, eg.dias_germinacion,
                   eg.tasa_germinacion_real, eg.notas,
                   lc.id AS lote_cultivo_id,
                   lc.nombre AS lote_cultivo_nombre
            FROM evento_germinacion eg
            JOIN lote_cultivo lc ON lc.id = eg.lote_cultivo_id
            JOIN movimiento_semilla m ON m.id = eg.movimiento_semilla_id
            WHERE m.lote_semilla_id = ?
            ORDER BY eg.fecha_siembra ASC
        """, (semilla_id,)).fetchall()

    return templates.TemplateResponse(request, "lotes/detalle_semilla.html", {
        "lote": lote,
        "stock_actual": stock_actual,
        "movimientos": movimientos,
        "germinaciones": germinaciones,
    })
