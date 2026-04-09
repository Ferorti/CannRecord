from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from routers import cultivares, lotes, laboratorio, ambiente
from base_datos import get_db

app = FastAPI(title="BioSeed", description="Plataforma de bioinformática para Cannabis sativa")

app.mount("/static", StaticFiles(directory="static"), name="static")

templates = Jinja2Templates(directory="templates")

app.include_router(cultivares.router)
app.include_router(lotes.router)
app.include_router(laboratorio.router)
app.include_router(ambiente.router)


@app.get("/")
def inicio(request: Request):
    with get_db() as db:
        total_cultivares = db.execute("SELECT COUNT(*) FROM cultivar").fetchone()[0]
        plantas_activas = db.execute("SELECT COUNT(*) FROM planta WHERE estado='activa'").fetchone()[0]
        total_lotes = db.execute("SELECT COUNT(*) FROM lote_cultivo").fetchone()[0]
        lotes_cosechados = db.execute("SELECT COUNT(*) FROM lote_cultivo WHERE fecha_cosecha_real IS NOT NULL").fetchone()[0]
        muestras_por_estado = db.execute(
            "SELECT estado, COUNT(*) as n FROM muestra GROUP BY estado ORDER BY n DESC"
        ).fetchall()
        resultados_recientes = db.execute("""
            SELECT rl.nombre_laboratorio, rl.fecha_analisis, rl.estado, m.codigo_laboratorio
            FROM resultado_laboratorio rl
            JOIN muestra m ON m.id = rl.muestra_id
            ORDER BY rl.fecha_analisis DESC
            LIMIT 5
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

    return templates.TemplateResponse(request, "inicio.html", {
        "total_cultivares": total_cultivares,
        "plantas_activas": plantas_activas,
        "total_lotes": total_lotes,
        "lotes_cosechados": lotes_cosechados,
        "muestras_por_estado": muestras_por_estado,
        "resultados_recientes": resultados_recientes,
        "lecturas_ambiente": lecturas_ambiente,
    })
