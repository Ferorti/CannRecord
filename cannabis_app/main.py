from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from routers import cultivares, lotes, laboratorio, ambiente, genomica, fenotipos, reportes, registro, registro_institucional, bioinformatica
from base_datos import get_db, inicializar_schemas

app = FastAPI(title="BioSeed", description="Plataforma de bioinformática para Cannabis sativa")

inicializar_schemas()

app.mount("/static", StaticFiles(directory="static"), name="static")

templates = Jinja2Templates(directory="templates")

app.include_router(cultivares.router)
app.include_router(lotes.router)
app.include_router(laboratorio.router)
app.include_router(ambiente.router)
app.include_router(genomica.router)
app.include_router(fenotipos.router)
app.include_router(reportes.router)
app.include_router(registro.router)
app.include_router(registro_institucional.router)
app.include_router(bioinformatica.router)


@app.get("/")
def inicio(request: Request):
    with get_db() as db:
        # ── Totales globales (todas las orgs) ──
        total_cultivares = db.execute("SELECT COUNT(*) FROM cultivar").fetchone()[0]
        plantas_activas  = db.execute("SELECT COUNT(*) FROM planta WHERE estado='activa'").fetchone()[0]
        total_lotes      = db.execute("SELECT COUNT(*) FROM lote_cultivo").fetchone()[0]
        lotes_cosechados = db.execute(
            "SELECT COUNT(*) FROM lote_cultivo WHERE fecha_cosecha_real IS NOT NULL"
        ).fetchone()[0]

        muestras_por_estado = db.execute(
            "SELECT estado, COUNT(*) as n FROM muestra GROUP BY estado ORDER BY n DESC"
        ).fetchall()

        resultados_recientes = db.execute("""
            SELECT rl.nombre_laboratorio, rl.fecha_analisis, rl.estado,
                   m.codigo_laboratorio, lc.nombre as lote_nombre
            FROM resultado_laboratorio rl
            JOIN muestra m        ON m.id   = rl.muestra_id
            JOIN lote_cosecha lcos ON lcos.id = m.lote_cosecha_id
            JOIN lote_cultivo lc  ON lc.id  = lcos.lote_cultivo_id
            ORDER BY rl.fecha_analisis DESC
            LIMIT 6
        """).fetchall()

        lecturas_ambiente = db.execute("""
            SELECT z.nombre as zona, la.valor, la.timestamp
            FROM lectura_ambiental la
            JOIN zona z ON z.id = la.zona_id
            WHERE la.metrica = 'temperatura_c'
              AND la.timestamp = (
                  SELECT MAX(timestamp) FROM lectura_ambiental
                  WHERE zona_id = la.zona_id AND metrica = 'temperatura_c'
              )
            GROUP BY la.zona_id
        """).fetchall()

        # ── Métricas específicas Canndico SRL ──
        canndico = db.execute(
            "SELECT id FROM organizacion WHERE nombre = 'Canndico SRL'"
        ).fetchone()
        canndico_id = canndico["id"]

        canndico_plantas_activas = db.execute("""
            SELECT COUNT(*) FROM planta p
            JOIN zona z  ON z.id  = p.zona_id
            JOIN sitio s ON s.id  = z.sitio_id
            WHERE s.org_id = ? AND p.estado = 'activa'
        """, (canndico_id,)).fetchone()[0]

        canndico_lotes_en_curso = db.execute("""
            SELECT COUNT(*) FROM lote_cultivo lc
            JOIN ciclo_cultivo cc ON cc.id = lc.ciclo_cultivo_id
            JOIN sitio s          ON s.id  = cc.sitio_id
            WHERE s.org_id = ? AND lc.fecha_cosecha_real IS NULL
        """, (canndico_id,)).fetchone()[0]

        canndico_total_lotes = db.execute("""
            SELECT COUNT(*) FROM lote_cultivo lc
            JOIN ciclo_cultivo cc ON cc.id = lc.ciclo_cultivo_id
            JOIN sitio s          ON s.id  = cc.sitio_id
            WHERE s.org_id = ?
        """, (canndico_id,)).fetchone()[0]

        canndico_resultados = db.execute("""
            SELECT rl.nombre_laboratorio, rl.fecha_analisis, rl.estado,
                   m.codigo_laboratorio, lc.nombre as lote_nombre
            FROM resultado_laboratorio rl
            JOIN muestra m         ON m.id    = rl.muestra_id
            JOIN lote_cosecha lcos ON lcos.id = m.lote_cosecha_id
            JOIN lote_cultivo lc   ON lc.id   = lcos.lote_cultivo_id
            JOIN ciclo_cultivo cc  ON cc.id   = lc.ciclo_cultivo_id
            JOIN sitio s           ON s.id    = cc.sitio_id
            WHERE s.org_id = ?
            ORDER BY rl.fecha_analisis DESC
            LIMIT 4
        """, (canndico_id,)).fetchall()

    return templates.TemplateResponse(request, "inicio.html", {
        # globales
        "total_cultivares":    total_cultivares,
        "plantas_activas":     plantas_activas,
        "total_lotes":         total_lotes,
        "lotes_cosechados":    lotes_cosechados,
        "muestras_por_estado": muestras_por_estado,
        "resultados_recientes": resultados_recientes,
        "lecturas_ambiente":   lecturas_ambiente,
        # Canndico
        "canndico_plantas_activas": canndico_plantas_activas,
        "canndico_lotes_en_curso":  canndico_lotes_en_curso,
        "canndico_total_lotes":     canndico_total_lotes,
        "canndico_resultados":      canndico_resultados,
    })
