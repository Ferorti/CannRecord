import io
from datetime import date

from fastapi import APIRouter, Request, HTTPException
from fastapi.responses import StreamingResponse
from fastapi.templating import Jinja2Templates

from reportlab.lib import colors
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

from base_datos import get_db

router = APIRouter(prefix="/reportes", tags=["reportes"])
templates = Jinja2Templates(directory="templates")

# ── Colores del PDF ──
_VERDE  = HexColor("#166534")
_GRIS   = HexColor("#f9fafb")
_NEGRO  = colors.black
_BLANCO = colors.white


def _estilo_tabla(cabecera: bool = True) -> TableStyle:
    reglas = [
        ("FONTSIZE",      (0, 0), (-1, -1), 8),
        ("ROWBACKGROUNDS",(0, 1), (-1, -1), [_BLANCO, _GRIS]),
        ("GRID",          (0, 0), (-1, -1), 0.3, HexColor("#e5e7eb")),
        ("VALIGN",        (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING",    (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING",   (0, 0), (-1, -1), 6),
    ]
    if cabecera:
        reglas += [
            ("BACKGROUND",  (0, 0), (-1, 0), _VERDE),
            ("TEXTCOLOR",   (0, 0), (-1, 0), _BLANCO),
            ("FONTNAME",    (0, 0), (-1, 0), "Helvetica-Bold"),
        ]
    return TableStyle(reglas)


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
    with get_db() as db:
        variedad = db.execute("""
            SELECT c.id, c.nombre_canonico, c.nombre_criador, c.notas,
                   o.nombre AS org_nombre
            FROM cultivar c
            JOIN organizacion o ON o.id = c.org_id
            WHERE c.id = ?
        """, (variedad_id,)).fetchone()

        if variedad is None:
            raise HTTPException(status_code=404, detail="Variedad no encontrada")

        quimiotipos = db.execute("""
            SELECT quimiotipo, thc_pct_min, thc_pct_max,
                   cbd_pct_min, cbd_pct_max, notas
            FROM quimiotipo_cultivar
            WHERE cultivar_id = ?
            ORDER BY quimiotipo
        """, (variedad_id,)).fetchall()

        lotes = db.execute("""
            SELECT lc.nombre, lc.fecha_cosecha_planificada,
                   lc.fecha_cosecha_real, lc.cantidad_plantas, cc.estado
            FROM lote_cultivo lc
            JOIN ciclo_cultivo cc ON cc.id = lc.ciclo_cultivo_id
            WHERE cc.cultivar_id = ?
            ORDER BY lc.fecha_cosecha_planificada
        """, (variedad_id,)).fetchall()

        analitos = db.execute("""
            SELECT irl.nombre_analito, irl.categoria_analito,
                   AVG(irl.valor) AS valor_promedio, irl.unidad
            FROM item_resultado_laboratorio irl
            JOIN resultado_laboratorio rl ON rl.id  = irl.resultado_lab_id
            JOIN muestra m                ON m.id   = rl.muestra_id
            JOIN lote_cosecha lcos        ON lcos.id = m.lote_cosecha_id
            JOIN lote_cultivo lc          ON lc.id  = lcos.lote_cultivo_id
            JOIN ciclo_cultivo cc         ON cc.id  = lc.ciclo_cultivo_id
            WHERE cc.cultivar_id = ?
            GROUP BY irl.nombre_analito, irl.unidad
            ORDER BY irl.categoria_analito, irl.nombre_analito
        """, (variedad_id,)).fetchall()

        fenotipos = db.execute("""
            SELECT rasgo, AVG(valor_numerico) AS promedio, unidad, categoria
            FROM observacion_fenotipica of_
            JOIN planta p               ON p.id  = of_.planta_id
            JOIN fuente_propagacion fp  ON fp.id = p.fuente_propagacion_id
            WHERE fp.cultivar_id = ? AND of_.valor_numerico IS NOT NULL
            GROUP BY rasgo, unidad
            ORDER BY categoria, rasgo
        """, (variedad_id,)).fetchall()

    # ── Construcción del PDF ──
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        rightMargin=2*cm, leftMargin=2*cm,
        topMargin=2*cm, bottomMargin=2*cm,
    )

    estilos = getSampleStyleSheet()
    s_titulo = ParagraphStyle("s_titulo", parent=estilos["Title"],
                              fontSize=20, textColor=_VERDE, spaceAfter=4)
    s_sub    = ParagraphStyle("s_sub",    parent=estilos["Normal"],
                              fontSize=10, textColor=colors.gray, spaceAfter=14)
    s_seccion= ParagraphStyle("s_seccion",parent=estilos["Heading2"],
                              fontSize=11, textColor=_VERDE, spaceBefore=14, spaceAfter=6)
    s_normal = ParagraphStyle("s_normal", parent=estilos["Normal"],
                              fontSize=9, spaceAfter=4)
    s_footer = ParagraphStyle("s_footer", parent=estilos["Normal"],
                              fontSize=7, textColor=colors.gray, alignment=1)

    e = []  # elementos

    # Header
    e.append(Paragraph("CannRecord", s_titulo))
    e.append(Paragraph(
        f"{variedad['nombre_canonico']} · {variedad['org_nombre']} · {date.today().isoformat()}",
        s_sub
    ))
    if variedad["notas"]:
        e.append(Paragraph(variedad["notas"], s_normal))
    e.append(Spacer(1, 0.3*cm))

    # Quimiotipos
    e.append(Paragraph("Perfil de quimiotipos", s_seccion))
    if quimiotipos:
        filas = [["Tipo", "THC mín %", "THC máx %", "CBD mín %", "CBD máx %", "Notas"]]
        for q in quimiotipos:
            filas.append([
                q["quimiotipo"].replace("_", " ").upper(),
                f"{q['thc_pct_min']:.1f}" if q["thc_pct_min"] is not None else "—",
                f"{q['thc_pct_max']:.1f}" if q["thc_pct_max"] is not None else "—",
                f"{q['cbd_pct_min']:.1f}" if q["cbd_pct_min"] is not None else "—",
                f"{q['cbd_pct_max']:.1f}" if q["cbd_pct_max"] is not None else "—",
                q["notas"] or "—",
            ])
        t = Table(filas, colWidths=[2.8*cm, 2*cm, 2*cm, 2*cm, 2*cm, None])
        t.setStyle(_estilo_tabla())
        e.append(t)
    else:
        e.append(Paragraph("Sin quimiotipos registrados.", s_normal))
    e.append(Spacer(1, 0.3*cm))

    # Lotes
    e.append(Paragraph("Datos de cultivo", s_seccion))
    if lotes:
        filas = [["Lote", "Cosecha planificada", "Cosecha real", "Plantas", "Estado"]]
        for l in lotes:
            filas.append([
                l["nombre"],
                l["fecha_cosecha_planificada"] or "—",
                l["fecha_cosecha_real"] or "—",
                str(l["cantidad_plantas"] or "—"),
                l["estado"],
            ])
        t = Table(filas, colWidths=[5*cm, 3.5*cm, 3.5*cm, 2*cm, None])
        t.setStyle(_estilo_tabla())
        e.append(t)
    else:
        e.append(Paragraph("Sin lotes de cultivo registrados.", s_normal))
    e.append(Spacer(1, 0.3*cm))

    # Analitos
    e.append(Paragraph("Resultados analíticos", s_seccion))
    if analitos:
        filas = [["Analito", "Categoría", "Valor promedio", "Unidad"]]
        for a in analitos:
            filas.append([
                a["nombre_analito"],
                a["categoria_analito"],
                f"{a['valor_promedio']:.3f}",
                a["unidad"],
            ])
        t = Table(filas, colWidths=[5*cm, 3.5*cm, 3.5*cm, None])
        t.setStyle(_estilo_tabla())
        e.append(t)
    else:
        e.append(Paragraph("Sin resultados analíticos disponibles.", s_normal))
    e.append(Spacer(1, 0.3*cm))

    # Fenotipos
    e.append(Paragraph("Observaciones fenotípicas", s_seccion))
    if fenotipos:
        filas = [["Rasgo", "Categoría", "Promedio", "Unidad"]]
        for f in fenotipos:
            filas.append([
                f["rasgo"].replace("_", " "),
                f["categoria"],
                f"{f['promedio']:.2f}" if f["promedio"] is not None else "—",
                f["unidad"] or "—",
            ])
        t = Table(filas, colWidths=[7*cm, 3*cm, 3*cm, None])
        t.setStyle(_estilo_tabla())
        e.append(t)
    else:
        e.append(Paragraph("Sin observaciones fenotípicas disponibles.", s_normal))

    e.append(Spacer(1, 1*cm))
    e.append(Paragraph("Generado por CannRecord · Datos con fines demostrativos", s_footer))

    doc.build(e)
    buffer.seek(0)

    nombre = variedad["nombre_canonico"].replace(" ", "_")
    return StreamingResponse(
        buffer,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="variedad_{nombre}.pdf"'},
    )
