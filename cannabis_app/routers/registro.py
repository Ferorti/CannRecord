from fastapi import APIRouter, Request
from fastapi.templating import Jinja2Templates
from base_datos import get_db

router = APIRouter(prefix="/registro-operativo", tags=["registro"])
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
def lista_registro(request: Request):
    with get_db() as db:

        # ── Operaciones: log cronológico unificado ──────────────────────────
        filas = db.execute("""
            SELECT 'Siembra' AS tipo_evento,
                   ms.fecha AS fecha,
                   'movimiento_semilla' AS tabla_origen,
                   ms.id AS registro_id,
                   c.nombre_canonico || ' — ' || ms.motivo AS descripcion,
                   o.nombre AS organizacion,
                   ms.hash_contenido AS hash
            FROM movimiento_semilla ms
            JOIN lote_semilla ls ON ls.id = ms.lote_semilla_id
            JOIN cultivar c ON c.id = ls.cultivar_id
            JOIN organizacion o ON o.id = ls.org_id
            WHERE ms.tipo = 'siembra'

            UNION ALL

            SELECT 'Cosecha' AS tipo_evento,
                   lcos.fecha_cosecha AS fecha,
                   'lote_cosecha' AS tabla_origen,
                   lcos.id AS registro_id,
                   lcu.nombre || ' — ' || lcos.peso_seco_kg || ' kg secos' AS descripcion,
                   o.nombre AS organizacion,
                   lcos.hash_contenido AS hash
            FROM lote_cosecha lcos
            JOIN lote_cultivo lcu ON lcu.id = lcos.lote_cultivo_id
            JOIN ciclo_cultivo cc ON cc.id = lcu.ciclo_cultivo_id
            JOIN sitio s ON s.id = cc.sitio_id
            JOIN organizacion o ON o.id = s.org_id

            UNION ALL

            SELECT 'Resultado laboratorio' AS tipo_evento,
                   rl.fecha_analisis AS fecha,
                   'resultado_laboratorio' AS tabla_origen,
                   rl.id AS registro_id,
                   rl.nombre_laboratorio || ' — ' || rl.metodo AS descripcion,
                   o.nombre AS organizacion,
                   rl.hash_contenido AS hash
            FROM resultado_laboratorio rl
            JOIN muestra m ON m.id = rl.muestra_id
            JOIN lote_cosecha lcos ON lcos.id = m.lote_cosecha_id
            JOIN lote_cultivo lcu ON lcu.id = lcos.lote_cultivo_id
            JOIN ciclo_cultivo cc ON cc.id = lcu.ciclo_cultivo_id
            JOIN sitio s ON s.id = cc.sitio_id
            JOIN organizacion o ON o.id = s.org_id

            UNION ALL

            SELECT 'Tratamiento' AS tipo_evento,
                   et.timestamp AS fecha,
                   'evento_tratamiento' AS tabla_origen,
                   et.id AS registro_id,
                   et.tipo_evento AS descripcion,
                   o.nombre AS organizacion,
                   et.hash_contenido AS hash
            FROM evento_tratamiento et
            JOIN lote_cultivo lcu ON lcu.id = et.lote_cultivo_id
            JOIN ciclo_cultivo cc ON cc.id = lcu.ciclo_cultivo_id
            JOIN sitio s ON s.id = cc.sitio_id
            JOIN organizacion o ON o.id = s.org_id

            UNION ALL

            SELECT 'Nuevo lote' AS tipo_evento,
                   lcu.creado_en AS fecha,
                   'lote_cultivo' AS tabla_origen,
                   lcu.id AS registro_id,
                   lcu.nombre AS descripcion,
                   o.nombre AS organizacion,
                   lcu.hash_contenido AS hash
            FROM lote_cultivo lcu
            JOIN ciclo_cultivo cc ON cc.id = lcu.ciclo_cultivo_id
            JOIN sitio s ON s.id = cc.sitio_id
            JOIN organizacion o ON o.id = s.org_id

            UNION ALL

            SELECT 'Compra semillas' AS tipo_evento,
                   ms.fecha AS fecha,
                   'movimiento_semilla' AS tabla_origen,
                   ms.id AS registro_id,
                   c.nombre_canonico || ' — ' || ABS(ms.cantidad) || ' unidades descartadas' AS descripcion,
                   o.nombre AS organizacion,
                   ms.hash_contenido AS hash
            FROM movimiento_semilla ms
            JOIN lote_semilla ls ON ls.id = ms.lote_semilla_id
            JOIN cultivar c ON c.id = ls.cultivar_id
            JOIN organizacion o ON o.id = ls.org_id
            WHERE ms.tipo = 'descarte'

            ORDER BY fecha DESC
        """).fetchall()

        operaciones = []
        for row in filas:
            op = dict(row)
            op["fecha_fmt"] = _fmt_fecha(op.get("fecha"))
            operaciones.append(op)

        # ── Regulatorio: agrupado por ciclo ─────────────────────────────────
        hitos_rows = db.execute("""
            SELECT hr.id, hr.tipo_hito, hr.fecha_hito, hr.organismo,
                   hr.numero_expediente, hr.resultado, hr.descripcion,
                   hr.hash_contenido AS hash,
                   COALESCE(cc.nombre, 'Sin ciclo') AS ciclo_nombre,
                   lc.nombre AS lote_nombre,
                   o.nombre AS org_nombre
            FROM hito_regulatorio hr
            LEFT JOIN ciclo_cultivo cc ON cc.id = hr.ciclo_cultivo_id
            LEFT JOIN lote_cultivo lc ON lc.id = hr.lote_cultivo_id
            LEFT JOIN sitio s ON s.id = cc.sitio_id
            LEFT JOIN organizacion o ON o.id = s.org_id
            ORDER BY cc.nombre, hr.fecha_hito DESC
        """).fetchall()

        por_ciclo = {}
        for h in hitos_rows:
            ciclo = h["ciclo_nombre"]
            if ciclo not in por_ciclo:
                por_ciclo[ciclo] = []
            por_ciclo[ciclo].append(h)

    return templates.TemplateResponse(request, "registro/lista.html", {
        "operaciones": operaciones,
        "por_ciclo": por_ciclo,
    })
