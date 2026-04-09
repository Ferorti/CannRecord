# CLAUDE.md — Cannabis Demo App

## Contexto del proyecto

Plataforma de banco de datos y bioinformática para cannabis (*Cannabis sativa*).
Objetivo inmediato: demo navegable de ~20 minutos para contactos institucionales.
Objetivo a largo plazo: demostrar capacidad técnica transferible a otros sectores agrícolas
(vitivinicultura, semillas, olivicultura).

**No es un producto comercial en esta etapa. Es un demostrador técnico.**

---

## Stack

- **Backend:** FastAPI (Python)
- **Frontend:** HTMX + Jinja2 + Tailwind CSS (via CDN, sin build step)
- **Base de datos:** SQLite (`cannabis_demo.db`) — migración a PostgreSQL planificada
- **Sin ORM:** SQL directo con `sqlite3` de la stdlib

---

## Convenciones obligatorias

- Todo nombre de variable, función, clase, comentario y string de interfaz: **en español**
- Nombres de archivos y carpetas: **en español**
- Excepción: nombres de librerías, imports, y convenciones propias de Python (ej. `__init__`, `self`)
- Fechas almacenadas como `TEXT` ISO 8601: `'YYYY-MM-DD'` o `'YYYY-MM-DDTHH:MM:SS'`
- JSON almacenado como `TEXT` serializado — deserializar con `json.loads()` al leer
- Booleanos en SQLite: `INTEGER` 0/1
- **Siempre** ejecutar `PRAGMA foreign_keys = ON` al abrir cada conexión

---

## Archivos de datos (ya existen, no regenerar)

```
cannabis_demo.db    # base SQLite con datos fake ya cargados
schema.sql          # esquema completo en SQLite
seed_data.py        # script que pobló la base (referencia)
```

Estos archivos van en la raíz del proyecto.
**No borrar ni regenerar la base de datos.** Si se necesita resetear: `python seed_data.py`.

---

## Estructura del proyecto

```
cannabis_app/
├── main.py                  # instancia FastAPI, monta routers, configura Jinja2
├── base_datos.py            # conexión SQLite, función get_db()
├── modelos/
│   ├── __init__.py
│   ├── cultivar.py          # Pydantic schemas para cultivar, quimiotipo, alias
│   ├── lote.py              # ciclo_cultivo, lote_cultivo, lote_cosecha
│   ├── laboratorio.py       # muestra, resultado_laboratorio, item_resultado
│   └── ambiente.py          # lectura_ambiental, dispositivo_sensor
├── routers/
│   ├── __init__.py
│   ├── cultivares.py        # /cultivares/*
│   ├── lotes.py             # /lotes/*
│   ├── laboratorio.py       # /laboratorio/*
│   └── ambiente.py          # /ambiente/*
├── templates/
│   ├── base.html            # layout principal con sidebar y navbar
│   ├── inicio.html          # dashboard resumen
│   ├── cultivares/
│   │   ├── lista.html
│   │   └── detalle.html
│   ├── lotes/
│   │   ├── lista.html
│   │   └── trazabilidad.html
│   ├── laboratorio/
│   │   └── perfil_analitico.html
│   └── ambiente/
│       └── dashboard.html
└── static/
    └── (vacío — Tailwind y HTMX via CDN)
```

---

## Pantallas del demo (por orden de prioridad)

1. **Inicio / Dashboard** (`/`) — resumen: plantas activas, lotes en curso, últimos resultados de lab
2. **Cultivares** (`/cultivares`) — lista y detalle con quimiotipos, aliases, plantas asociadas
3. **Trazabilidad de lote** (`/lotes/{id}/trazabilidad`) — línea de tiempo desde propagación hasta laboratorio
4. **Perfil analítico** (`/laboratorio/perfil`) — cannabinoides y terpenos por lote, comparación entre ciclos
5. **Ambiente** (`/ambiente`) — gráfico de temperatura, HR y CO₂ de la sala de floración

---

## Diseño visual

- Tailwind CSS via CDN (sin `npm`, sin build)
- HTMX via CDN para interactividad parcial (filtros, tabs, carga de gráficos)
- Paleta: tonos verdes oscuros y grises neutros — aspecto técnico/científico, no de e-commerce
- Mobile-first: el demo tiene que ser navegable desde celular
- Sin librerías de componentes externas — HTML + Tailwind directo
- Gráficos: Chart.js via CDN (simple, sin dependencias)

---

## Patrones de código

### Conexión a la base

```python
# base_datos.py
import sqlite3
from contextlib import contextmanager

DB_PATH = "cannabis_demo.db"

@contextmanager
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()
```

### Router típico

```python
# routers/cultivares.py
from fastapi import APIRouter, Request
from fastapi.templating import Jinja2Templates
from base_datos import get_db

router = APIRouter(prefix="/cultivares", tags=["cultivares"])
templates = Jinja2Templates(directory="templates")

@router.get("/")
def lista_cultivares(request: Request):
    with get_db() as db:
        cultivares = db.execute("SELECT * FROM cultivar").fetchall()
    return templates.TemplateResponse("cultivares/lista.html",
        {"request": request, "cultivares": cultivares})
```

### Template base (estructura esperada)

```html
<!-- base.html -->
<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <script src="https://cdn.tailwindcss.com"></script>
  <script src="https://unpkg.com/htmx.org@1.9.10"></script>
  <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
  <title>{% block titulo %}BioSeed{% endblock %}</title>
</head>
<body>
  <!-- sidebar + navbar + {% block contenido %}{% endblock %} -->
</body>
</html>
```

---

## Cómo levantar el proyecto

```bash
# 1. Crear entorno virtual
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 2. Instalar dependencias
pip install fastapi uvicorn jinja2 python-multipart

# 3. Levantar el servidor
uvicorn main:app --reload

# 4. Abrir en el navegador
# http://localhost:8000
```

No se necesita Docker, PostgreSQL, Node.js ni ninguna otra dependencia.

---

## Qué no hacer

- No agregar autenticación real en esta etapa (el demo no la necesita)
- No implementar endpoints de escritura/edición todavía — el demo es de lectura
- No usar React, Vue ni ningún framework JS — solo HTMX
- No instalar Tailwind como paquete npm — solo CDN
- No agregar módulos de genómica avanzada (GWAS, transcriptómica) — están en la DB pero fuera del alcance del demo
- No cambiar el schema de la base de datos sin actualizar `schema.sql` y `seed_data.py`
