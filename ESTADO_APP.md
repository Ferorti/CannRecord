# Estado actual de Cannabis Demo App

> Documento de referencia para onboarding de IAs colaboradoras.
> Refleja el estado real del código y la base de datos al momento de su última actualización.
> Actualizar este archivo cada vez que se modifique la app.

---

## Contexto general

**Canndico Agricultura digital** es una plataforma de banco de datos y bioinformática para *Cannabis sativa*.
El objetivo inmediato es un demo navegable de ~20 minutos para contactos institucionales.
**No es un producto comercial.** Es un demostrador técnico.

El frontend actual es una solución temporal para visualizar datos (HTMX + Jinja2 + Tailwind).
En una etapa posterior se rediseñará de forma más robusta.

---

## Stack técnico

| Capa | Tecnología |
|---|---|
| Backend | FastAPI (Python) |
| Frontend | HTMX + Jinja2 + Tailwind CSS via CDN |
| Base de datos | SQLite (`cannabis_demo.db`) — sin ORM, SQL directo con `sqlite3` |
| Gráficos | Chart.js via CDN (no implementado aún) |
| Entorno | conda env `canndenv` en `/home/kspr/miniconda3/envs/canndenv` |
| Servidor de dev | `uvicorn main:app --reload` desde `cannabis_app/` |

**Sin:** Docker, Node.js, npm, build steps, autenticación, endpoints de escritura.

---

## Estructura de archivos

```
canndapp/
├── cannabis_demo.db         # Base SQLite con datos reales Canndico cargados
├── schema.sql               # Esquema base
├── schema_genomico.sql      # Esquema tablas genómicas (CREATE TABLE IF NOT EXISTS)
├── schema_fenotipos_regulatorio.sql  # Esquema fenotipos y regulatorio
├── schema_semillas.sql      # Esquema módulo semillas (lote_semilla, movimiento_semilla, evento_germinacion, vista stock_semilla)
├── migrar_datos_reales.py   # PASO 1: entidades base — orgs, sitios, zonas, variedades, FP, usuarios
├── seed_canndico.py         # PASO 2: datos operacionales Canndico (importa IDs de migrar_datos_reales)
│   # IDs canónicos exportados: CICLO_N01/EX01/N02, LC_*, LCOS_*, MUE_*, RL_*, sensores, lote semilla
├── seed_data.py             # Script original de datos demo BioSeed (referencia — NO ejecutado en DB actual)
├── seed_genomica.py         # Script tablas genómicas — ejecutado 2026-05-28 (INSERT OR IGNORE, IDs fijos, muestra SAR1053-GEN vinculada a CV_C1QCBD/SITIO_INTA)
├── seed_fenotipos.py        # PASO 3: observaciones fenotípicas (1125 filas) + hitos regulatorios (16 filas)
├── seed_genomica.py         # PASO 4: tablas genómicas SAR1053 (INSERT OR IGNORE, IDs fijos)
├── seed_semillas.py         # PASO 5: banco de semillas C1-QCBD (CEIS, 200 unidades) + movimientos
│   # C1-QCBD: lote SEM-CEIS-C1QCBD-2024-01, stock actual 164 (descarte 6, siembra 30 → 28 plantas N-02)
│   # Aromito: ya cubierto por seed_canndico.py (NISOR SRL, stock actual 472)
├── seed_hashes.py           # PASO 6: hashes SHA-256 de integridad en 6 tablas
│   # NOTA 2026-05-28: pipeline completo ejecutado. DB íntegra (validar_db.py: 0 errores, 0 warnings).
├── ESTADO_APP.md            # Este archivo
├── ESTADO_DB.md             # Informe detallado del estado de la base de datos (tablas, columnas, datos, scripts)
└── cannabis_app/
    ├── main.py              # Instancia FastAPI, monta routers, ruta /
    ├── base_datos.py        # get_db() + inicializar_schemas() (genómico + fenotipos/regulatorio + semillas)
    ├── modelos/
    │   ├── cultivar.py
    │   ├── lote.py
    │   ├── laboratorio.py
    │   └── ambiente.py
    ├── routers/
    │   ├── cultivares.py    # /variedades/*
    │   ├── lotes.py         # /trazabilidad/*  (incluye /semillas/{id})
    │   ├── laboratorio.py   # /perfiles-metabolicos/*
    │   ├── ambiente.py      # /ambiente/*
    │   ├── genomica.py      # /genetica-varietal/*
    │   ├── fenotipos.py     # /fenotipos/*
    │   ├── reportes.py      # /reportes/* (PDF estático informe_sar1053.pdf)
    │   ├── registro.py      # /registro-operativo/*
    │   ├── registro_institucional.py  # /registro-institucional/*
    │   └── bioinformatica.py  # /bioinformatica/*
    ├── templates/
    │   ├── base.html        # Layout con sidebar (incluye link Genómica)
    │   ├── inicio.html      # Dashboard
    │   ├── cultivares/
    │   │   ├── lista.html
    │   │   └── detalle.html
    │   ├── lotes/
    │   │   ├── lista.html         # /trazabilidad/ — pestañas Semillas / Cultivo / Cosecha
    │   │   ├── trazabilidad.html  # /trazabilidad/{id}/trazabilidad + sección Hitos al pie
    │   │   └── detalle_semilla.html  # /trazabilidad/semillas/{id} — detalle lote semilla
    │   ├── registro/
    │   │   └── lista.html         # /registro-operativo/ — tabla directa Operaciones (sin tabs)
    │   ├── registro_institucional/
    │   │   └── lista.html         # /registro-institucional/ — hitos por año + pills filtro
    │   ├── fenotipos/
    │   │   ├── lista.html         # /fenotipos/ — tabla agrupada por variedad
    │   │   └── detalle.html       # /fenotipos/{planta_id} — tabs por categoría + resumen
    │   ├── reportes/
    │   │   └── lista.html         # /reportes/ — índice con botones de descarga PDF
    │   └── bioinformatica/
    │       └── index.html         # /bioinformatica/ — iframe Shiny puerto 5111
    │   ├── laboratorio/
    │   │   └── perfil_analitico.html
    │   ├── ambiente/
    │   │   └── dashboard.html
    │   └── genomica/
    │       ├── lista.html   # /genetica-varietal/ — tabla de análisis
    │       └── detalle.html # /genetica-varietal/{muestra_id} — detalle SAR1053
    └── static/              # Vacío — todo via CDN
```

---

## Base de datos — Estructura de tablas

La DB usa UUIDs como TEXT para todas las PKs, excepto `lectura_ambiental` que usa INTEGER autoincremental.
Fechas como TEXT ISO 8601. JSON como TEXT serializado. Booleanos como INTEGER 0/1.

### organizacion
Organización propietaria de los datos. Hay 3 en el demo.

**Organizaciones del demo:**
- `BioSeed Argentina SRL` — Santa Fe, plan profesional
- `Canndico SRL` — Santa Fe, plan profesional (organización principal del demo)
- `Kannapedia` — reemplaza a CannSA en la DB actualizada. Aromito y Jagg Kush bajo esta org.

| Columna | Tipo | Notas |
|---|---|---|
| id | TEXT PK | UUID |
| nombre | TEXT NOT NULL | |
| pais | TEXT | |
| region | TEXT | |
| plan | TEXT NOT NULL | ej. `profesional` |
| creado_en | TEXT NOT NULL | ISO 8601 |

### usuario
3 usuarios de prueba en el demo.

| Columna | Tipo | Notas |
|---|---|---|
| id | TEXT PK | UUID |
| email | TEXT NOT NULL | |
| nombre | TEXT | |
| id_proveedor_auth | TEXT | OAuth externo (no usado en demo) |
| creado_en | TEXT NOT NULL | |

### membresia_organizacion
Tabla de unión usuario ↔ organización con rol.

| Columna | Tipo | Notas |
|---|---|---|
| usuario_id | TEXT PK | FK → usuario |
| org_id | TEXT PK | FK → organizacion |
| rol | TEXT NOT NULL | |
| activo | INTEGER NOT NULL | 0/1 |
| ingreso_en | TEXT NOT NULL | |

### sitio
Establecimiento físico. Hay 3 en el demo.

**Sitios del demo:**
- `Instalación Oliveros` — BioSeed Argentina SRL, indoor, Ruta Nacional 11 km 353, Oliveros, Santa Fe
- `Estación Experimental Agropecuaria INTA Oliveros` — Canndico SRL, outdoor, Oliveros, Santa Fe
- `Parque Industrial Independencia — Pergamino` — Kannapedia, outdoor, Ruta Provincial 32 km 18, Pergamino, Buenos Aires

| Columna | Tipo | Notas |
|---|---|---|
| id | TEXT PK | |
| org_id | TEXT NOT NULL | FK → organizacion |
| nombre | TEXT NOT NULL | |
| tipo | TEXT NOT NULL | |
| direccion | TEXT | |
| latitud | REAL | |
| longitud | REAL | |
| notas | TEXT | Agregada vía ALTER TABLE en migrar_datos_reales.py |
| creado_en | TEXT NOT NULL | DEFAULT datetime('now') |

### zona
Jerarquía física del sitio: sala → sector → banco. 11 zonas en el demo.

| Columna | Tipo | Notas |
|---|---|---|
| id | TEXT PK | |
| sitio_id | TEXT NOT NULL | FK → sitio |
| zona_padre_id | TEXT | FK → zona (autorreferencia) |
| nombre | TEXT NOT NULL | |
| nivel | TEXT NOT NULL | `sala`, `sector`, `banco` |
| area_m2 | REAL | |
| notas | TEXT | |

**Zonas del demo:**
- Invernaderos: `Invernadero 1 — Vegetativo`, `Invernadero 2 — Floración`
- Sectores: `Sector A`, `Sector B` (en cada invernadero)
- Exterior: `Predio Exterior`

### cultivar
Variedad genética de cannabis. 8 cultivares en el demo (2 originales + 6 nuevos con datos reales).

| Columna | Tipo | Notas |
|---|---|---|
| id | TEXT PK | |
| org_id | TEXT NOT NULL | FK → organizacion |
| nombre_canonico | TEXT NOT NULL | |
| nombre_criador | TEXT | |
| url_criador | TEXT | |
| notas | TEXT | |
| creado_en | TEXT NOT NULL | |
| extra | TEXT | **JSON serializado** con ficha técnica completa (ver detalle abajo) |

**Columna `extra` (JSON serializado — deserializar con `json.loads()`):**
Presente en los 6 cultivares nuevos; `NULL` en Norte Kush y Pampa CBD.
Campos disponibles dentro del JSON:

| Campo | Tipo JSON | Descripción |
|---|---|---|
| `descripcion` | string | Descripción general de la variedad |
| `dominancia` | string | Ej. `"indica 80% sativa 20%"` |
| `deriva` | string | Genética/cruzamientos de origen |
| `efecto` | string | Efectos del consumo |
| `aroma` | array de strings | Lista de descriptores aromáticos |
| `floracion_dias` | number | Días de floración |
| `rendimiento` | string | Descripción del rendimiento |
| `usos_terapeuticos` | array de strings | Usos terapéuticos listados |
| `uso_medicinal` | array de strings | Condiciones médicas aplicables |
| `anotaciones` | array de strings | Notas agronómicas (resistencias, etc.) |
| `siembra` | string | Condiciones óptimas de siembra |
| `recoleccion` | string | Guía de recolección |

**Cultivares del demo:**

| Nombre | Criador | Org | Quimiotipo | extra |
|---|---|---|---|---|
| Pampa CBD | BioSeed Argentina | BioSeed Argentina SRL | Tipo III + Tipo II | NULL |
| Norte Kush | BioSeed Argentina | BioSeed Argentina SRL | Tipo I (×2) | NULL |
| C1-QCBD | Canndico SRL | Canndico SRL | Tipo III | ✓ |
| Deep Mandarine | Canndico SRL | Canndico SRL | Tipo II | ✓ |
| Original Amnesia | Canndico SRL | Canndico SRL | Tipo I | ✓ |
| Purple Kush | Canndico SRL | Canndico SRL | Tipo I | ✓ |
| Aromito | Kannapedia | Kannapedia | Tipo III | ✓ |
| Jagg Kush | Kannapedia | Kannapedia | Tipo I | ✓ |

### alias_cultivar
Nombres alternativos de un cultivar. 11 registros.

| Columna | Tipo | Notas |
|---|---|---|
| id | TEXT PK | |
| cultivar_id | TEXT NOT NULL | FK → cultivar |
| alias | TEXT NOT NULL | |
| fuente | TEXT NOT NULL | |

### quimiotipo_cultivar
Perfil químico esperado de un cultivar. 10 registros (1–2 por cultivar).

| Columna | Tipo | Notas |
|---|---|---|
| id | TEXT PK | |
| cultivar_id | TEXT NOT NULL | FK → cultivar |
| quimiotipo | TEXT NOT NULL | `tipo_i` (THC), `tipo_ii` (mixto), `tipo_iii` (CBD) |
| thc_pct_min | REAL | |
| thc_pct_max | REAL | |
| cbd_pct_min | REAL | |
| cbd_pct_max | REAL | |
| notas | TEXT | |

### fuente_propagacion
Origen del material vegetal (semilla, esqueje, etc.). 3 registros.

| Columna | Tipo | Notas |
|---|---|---|
| id | TEXT PK | |
| cultivar_id | TEXT NOT NULL | FK → cultivar |
| tipo | TEXT NOT NULL | |
| proveedor | TEXT | |
| fecha_adquisicion | TEXT | |
| codigo_lote | TEXT | |
| condiciones_almacen | TEXT | |
| extra | TEXT | JSON serializado con datos adicionales |
| notas | TEXT | |
| creado_en | TEXT NOT NULL | |

### planta
Planta individual. 24 plantas en el demo.

| Columna | Tipo | Notas |
|---|---|---|
| id | TEXT PK | |
| fuente_propagacion_id | TEXT NOT NULL | FK → fuente_propagacion |
| zona_id | TEXT NOT NULL | FK → zona |
| codigo_tag | TEXT NOT NULL | Etiqueta física |
| sexo | TEXT | `femenino`, `masculino`, etc. |
| fecha_plantacion | TEXT | |
| estado | TEXT NOT NULL | `activa`, `cosechada`, `descartada` |
| etapa_fenologica | TEXT | `vegetativo`, `pre_floracion`, `floracion`, `cosechada` |
| motivo_descarte | TEXT | |
| notas | TEXT | |
| creado_en | TEXT NOT NULL | |

**Datos del demo:** 10 activas (en floración / pre-floración), 14 cosechadas. Norte Kush: 10 plantas (4 activas). Pampa CBD: 14 plantas (6 activas). Nota: Pampa CBD tiene 2 registros en `fuente_propagacion`, por lo que los JOINs ingenuos duplican conteos — usar `COUNT(DISTINCT p.id)`.

### ciclo_cultivo
Ciclo productivo completo de un cultivar en un sitio. 2 ciclos.

| Columna | Tipo | Notas |
|---|---|---|
| id | TEXT PK | |
| sitio_id | TEXT NOT NULL | FK → sitio |
| cultivar_id | TEXT NOT NULL | FK → cultivar |
| nombre | TEXT NOT NULL | |
| fecha_inicio | TEXT | |
| fecha_fin | TEXT | |
| estado | TEXT NOT NULL | |
| notas | TEXT | |
| creado_en | TEXT NOT NULL | |

### lote_cultivo
Grupo de plantas dentro de un ciclo. 4 lotes.

| Columna | Tipo | Notas |
|---|---|---|
| id | TEXT PK | |
| ciclo_cultivo_id | TEXT NOT NULL | FK → ciclo_cultivo |
| nombre | TEXT NOT NULL | |
| fecha_cosecha_planificada | TEXT | |
| fecha_cosecha_real | TEXT | NULL si aún no cosechado |
| cantidad_plantas | INTEGER | |
| notas | TEXT | |
| creado_en | TEXT NOT NULL | |

**Datos del demo:** 4 lotes, 2 con cosecha real registrada.

### lote_cultivo_planta
Tabla de unión lote ↔ planta con fechas de ingreso/egreso. 24 registros.

| Columna | Tipo | Notas |
|---|---|---|
| lote_cultivo_id | TEXT PK | FK → lote_cultivo |
| planta_id | TEXT PK | FK → planta |
| fecha_ingreso | TEXT NOT NULL | |
| fecha_egreso | TEXT | |
| motivo_egreso | TEXT | |

### lote_cosecha
Resultado de la cosecha de un lote. 2 registros.

| Columna | Tipo | Notas |
|---|---|---|
| id | TEXT PK | |
| lote_cultivo_id | TEXT NOT NULL | FK → lote_cultivo |
| fecha_cosecha | TEXT NOT NULL | |
| peso_fresco_kg | REAL | |
| peso_seco_kg | REAL | |
| humedad_pct | REAL | |
| peso_trim_kg | REAL | |
| metodo_cosecha | TEXT | |
| usuario_operador_id | TEXT | FK → usuario |
| notas | TEXT | |
| creado_en | TEXT NOT NULL | |

### muestra
Muestra de laboratorio tomada de planta o lote de cosecha. 11 muestras.

| Columna | Tipo | Notas |
|---|---|---|
| id | TEXT PK | |
| planta_id | TEXT | FK → planta (nullable) |
| lote_cosecha_id | TEXT | FK → lote_cosecha (nullable) |
| tipo_tejido | TEXT NOT NULL | `flor`, `hoja` |
| fecha_recoleccion | TEXT NOT NULL | |
| usuario_recolector_id | TEXT | FK → usuario |
| codigo_laboratorio | TEXT | Código externo del lab |
| cadena_custodia | TEXT | |
| estado | TEXT NOT NULL | `enviada`, `recibida`, `analizada` |
| notas | TEXT | |
| creado_en | TEXT NOT NULL | |

**Datos del demo:** 6 analizadas, 3 recibidas, 2 enviadas.

### resultado_laboratorio
Informe de análisis de una muestra. 4 resultados.

| Columna | Tipo | Notas |
|---|---|---|
| id | TEXT PK | |
| muestra_id | TEXT NOT NULL | FK → muestra |
| nombre_laboratorio | TEXT NOT NULL | ej. `LabCannabis Rosario` |
| metodo | TEXT | |
| fecha_analisis | TEXT | |
| url_informe | TEXT | |
| hash_informe | TEXT | Hash para verificación de integridad |
| estado | TEXT NOT NULL | `pendiente`, `validado` |
| creado_en | TEXT NOT NULL | |

### item_resultado_laboratorio
Valor individual por analito dentro de un resultado. 34 ítems.

| Columna | Tipo | Notas |
|---|---|---|
| id | TEXT PK | |
| resultado_lab_id | TEXT NOT NULL | FK → resultado_laboratorio |
| nombre_analito | TEXT NOT NULL | ej. `THC`, `CBD`, `Mirceno` |
| categoria_analito | TEXT NOT NULL | `canabinoide`, `terpeno` |
| valor | REAL NOT NULL | |
| unidad | TEXT NOT NULL | ej. `%`, `mg/g` |
| lod | REAL | Límite de detección |
| loq | REAL | Límite de cuantificación |
| sobre_loq | INTEGER | 0/1 |
| flag_qc | TEXT | |

### dispositivo_sensor
Sensor ambiental instalado en una zona. 2 dispositivos.

| Columna | Tipo | Notas |
|---|---|---|
| id | TEXT PK | UUID |
| sitio_id | TEXT NOT NULL | FK → sitio |
| zona_id | TEXT | FK → zona |
| tipo | TEXT NOT NULL | |
| modelo | TEXT | |
| numero_serie | TEXT | |
| fecha_calibracion | TEXT | |
| intervalo_muestreo_segundos | INTEGER | |
| activo | INTEGER NOT NULL | 0/1 |

### lectura_ambiental
Serie temporal de mediciones ambientales. 400 lecturas.

| Columna | Tipo | Notas |
|---|---|---|
| id | INTEGER PK | Autoincremental |
| dispositivo_id | TEXT NOT NULL | FK → dispositivo_sensor |
| zona_id | TEXT NOT NULL | FK → zona |
| timestamp | TEXT NOT NULL | ISO 8601 |
| metrica | TEXT NOT NULL | `temperatura_c`, `hr_pct`, `vpd_kpa`, `co2_ppm` |
| valor | REAL NOT NULL | |
| unidad | TEXT | `°C`, `%`, `kPa`, `ppm` |
| flag_qc | TEXT | `ok` u otros |

**Estructura:** una fila por métrica por timestamp (formato long/tidy). Para obtener temperatura + HR juntas hay que pivotar o hacer JOIN consigo misma.

### evento_tratamiento
Registro de intervenciones agronómicas. 20 eventos.

| Columna | Tipo | Notas |
|---|---|---|
| id | TEXT PK | |
| lote_cultivo_id | TEXT | FK → lote_cultivo |
| zona_id | TEXT | FK → zona |
| tipo_evento | TEXT NOT NULL | `riego`, `nutricion`, `poda`, `ipm`, `trasplante`, `cambio_luz`, `conduccion` |
| timestamp | TEXT NOT NULL | |
| duracion_minutos | INTEGER | |
| usuario_aplicador_id | TEXT | FK → usuario |
| parametros | TEXT | JSON serializado |
| notas | TEXT | |

### panel_marcadores
Panel de marcadores genéticos. 1 panel en el demo.

| Columna | Tipo | Notas |
|---|---|---|
| id | TEXT PK | |
| nombre | TEXT NOT NULL | |
| version | TEXT | |
| cantidad_marcadores | INTEGER | |
| tecnologia | TEXT | |
| descripcion | TEXT | |
| creado_en | TEXT NOT NULL | |

### perfil_marcadores
Perfil genético de una muestra contra un panel. 4 perfiles.

| Columna | Tipo | Notas |
|---|---|---|
| id | TEXT PK | |
| muestra_id | TEXT NOT NULL | FK → muestra |
| panel_id | TEXT NOT NULL | FK → panel_marcadores |
| fecha_generacion | TEXT | |
| es_referencia | INTEGER NOT NULL | 0/1 |
| datos_perfil | TEXT NOT NULL | JSON serializado con los marcadores |
| notas | TEXT | |
| creado_en | TEXT NOT NULL | |

### comparacion_identidad
Resultado de comparar dos perfiles genéticos. 2 comparaciones.

| Columna | Tipo | Notas |
|---|---|---|
| id | TEXT PK | |
| perfil_consulta_id | TEXT NOT NULL | FK → perfil_marcadores |
| perfil_referencia_id | TEXT NOT NULL | FK → perfil_marcadores |
| puntaje_similitud | REAL | 0.0 a 1.0 |
| coincidencia | INTEGER | 0/1 |
| metodo | TEXT | |
| fecha_ejecucion | TEXT | |
| notas | TEXT | |

---

## Secciones de la app

### GET `/` — Dashboard de inicio
**Estado:** implementado.

Muestra un resumen ejecutivo del estado actual del sistema:
- **Header:** `flex justify-between items-center` con `<h1>Monitor de recursos</h1>` a la izquierda y logo `static/img/logo_blanco.svg` (`h-16`) a la derecha.
- **4 tarjetas globales:** colores en el mismo orden que las métricas de ambiente — variedades (red-400), plantas activas (blue-400), lotes totales (green-400), lotes cosechados (violet-400). Solo el número grande lleva color; el label permanece en gray-500.
- **Sección Canndico SRL:** los tres números (plantas activas, lotes en curso, resultados lab) en sky-400 (celeste).
- **Sección destacada Canndico SRL:** métricas de plantas activas, lotes en curso y últimos resultados de lab
- **Fila inferior `lg:grid-cols-2`:** "Últimos resultados de laboratorio" (izquierda) + "Temperatura por zona" (derecha). La card "Muestras por estado" fue eliminada.

### GET `/variedades/` — Lista de variedades
**Estado:** implementado.

Cards en grid `md:grid-cols-2`, una por cultivar. Cada card es `flex items-stretch overflow-hidden`: contenido con `p-5 flex-1` a la izquierda + imagen real a la derecha (`w-24 md:w-36`, `self-stretch`, `border-l`, `rounded-r-xl overflow-hidden`, `object-cover object-center`). Imagen resuelta desde dict Jinja2 `imagenes` en el template (C1-QCBD→qcbd.png, Deep Mandarine→deep_manadarine.png, Jagg Kush→jagg_kush.jpeg, Purple Kush→purple_kush.png, Aromito→aromito.png, resto→generic.png). Archivos en `static/img/`. Ordenadas por `total_plantas DESC`. Muestra:
- Nombre canónico y criador
- Badges por quimiotipo con color semántico
- Plantas activas / total
- Notas (truncadas con `line-clamp-2`)
- Link a detalle

Query: ordenada por `total_plantas DESC, nombre_canonico`. Quimiotipos en consulta separada, indexados por `cultivar_id` en Python.

### GET `/variedades/{id}` — Detalle de variedad
**Estado:** implementado con solapas Alpine.js.

`{id}` es UUID (TEXT). Devuelve 404 si no existe. Sistema de **5 solapas** (`x-data="{ solapa: 'resumen' }"` en el template, Alpine.js v3):

- **Resumen:** quimiotipos (tabla con badge coloreado, rango THC%/CBD%, notas) + aliases (lista con fuente en badge). Vista por defecto.
- **Plantas:** tabla con código_tag, zona, estado (badge), etapa fenológica, fecha plantación. Join: `planta → fuente_propagacion → cultivar`.
- **Lotes:** tabla con nombre, ciclo, fecha cosecha planificada, fecha cosecha real (o badge "en curso"), cantidad de plantas (COUNT DISTINCT), link a trazabilidad. Join: `ciclo_cultivo.cultivar_id = ?`.
- **Laboratorio:** tabla con código de muestra, fecha análisis, laboratorio, método, THC (columna fija), CBD (columna fija), estado (badge). Union query: plantas vía `fuente_propagacion` + muestras vía `lote_cosecha → lote_cultivo → ciclo_cultivo`. THC/CBD buscados con LIKE en `item_resultado_laboratorio`.
- **Genómica:** tabla con planta (código_tag), fecha análisis, secuenciador, quimiotipo inferido (badge), heterocigosidad %, total variantes, link a `/genomica/{muestra_id}`. Join: `analisis_genomico → muestra → planta → fuente_propagacion`, LEFT JOIN a `resultado_quimiotipo_genomico` y `resultado_diversidad`.

Solapas en móvil: scroll horizontal (`overflow-x-auto` + `min-w-max`) para que entren en pantallas chicas.

### GET `/fenotipos/` — Lista de plantas con fenotipos
**Estado:** implementado.

Acordeón por variedad. Solo muestra plantas con al menos una observación fenotípica. Cada grupo varietal es una sección desplegable Alpine.js (`x-data="{ abierto: true/false }"` + `x-collapse`): el primero abierto, el resto cerrados. Header del grupo: `bg-gray-800 hover:bg-gray-700`, barra verde lateral, nombre de variedad, conteo de plantas, flecha rotatoria. Filas de tabla con `onclick` row-click a `/fenotipos/{id}`. Columnas: código tag, zona (hidden md), estado (badge), total observaciones, última fecha (hidden lg).
Router agrupa las filas por variedad en Python y pasa un dict `grupos = {variedad: [plantas]}` al template.

### GET `/fenotipos/{planta_id}` — Detalle fenotípico de planta
**Estado:** implementado.

Header con código tag, variedad, zona. 4 tarjetas de resumen (altura, rendimiento, días a floración, densidad de tricomas). 4 secciones desplegables Alpine.js (acordeón con `x-collapse`): Morfológica, Fenológica, Productiva, Sanitaria. Primera sección abierta por defecto, resto cerradas. Header de cada sección: `bg-gray-800 hover:bg-gray-700`, flecha chevron que rota 180° al abrir. Dentro de cada sección: tabla con rasgo, valor numérico (verde) o categórico, unidad, etapa fenológica, fecha. Las observaciones se agrupan en Python por categoría y se pasan como `por_categoria = {cat: [obs]}`.

**Plugin Alpine x-collapse:** cargado en `base.html` vía CDN (`@alpinejs/collapse@3`) antes del script principal de Alpine.

### GET `/reportes/` — Índice de reportes
**Estado:** implementado.

Dos secciones:
- **Reportes por variedad:** lista de todos los cultivares con botón "Descargar PDF" → `GET /reportes/variedad/{id}`
- **Lotes cosechados:** lista de lotes con `fecha_cosecha_real IS NOT NULL` (botón "Próximamente" — descarga de lote no implementada aún)

### GET `/reportes/variedad/{id}` — PDF de variedad
**Estado:** implementado.

Devuelve siempre el archivo estático `static/informe_sar1053.pdf` como descarga (`FileResponse`, `filename="informe_sar1053.pdf"`). No genera PDF dinámicamente. El `variedad_id` del path es ignorado — la ruta existe para que los botones del índice funcionen en el demo.

### GET `/bioinformatica/` — Análisis bioinformático
**Estado:** implementado.

Renderiza un iframe apuntando a `http://127.0.0.1:5111` (aplicación Shiny local). Sin queries a la DB. El iframe ocupa `calc(100vh - 120px)` de alto. Mensaje de fallback dentro del iframe si Shiny no está corriendo. Ícono sidebar: `cpu-chip` (Heroicons outline).

### GET `/trazabilidad/` — Lista de lotes (Trazabilidad)
**Estado:** implementado con pestañas Alpine.js.

**Tres pestañas** (orden: Semillas → Cultivo → Cosecha). Pestaña por defecto: Semillas. La pestaña Regulatorio fue movida a `/registro-operativo/`.

**Pestaña "Semillas"** — tabla de lotes de semilla. Columnas: variedad (row click → detalle), código lote (hidden md), organización (hidden lg), stock inicial, stock actual (green-400 si > 0, red-400 si ≤ 0), fecha vencimiento est. (hidden md), estado (badge), eventos germinación (hidden lg).
Badge de estado: activo=verde, agotado/vencido=rojo, cuarentena=amarillo.
Query: subqueries correlacionadas para `stock_actual` y `eventos_germinacion` (evita multiplicación de filas por doble JOIN en movimiento_semilla).
Router pasa `lotes_semilla` al template.

**Pestaña "Cultivo"** — tabla de lotes de cultivo. Columnas: nombre lote, organización (hidden lg), sitio (hidden md), variedad (hidden md), plantas, fecha cosecha planificada, fecha cosecha real, estado, link a detalle.
Badge de estado: `fecha_cosecha_real IS NULL` → "en curso" (verde); `lote_cosecha_id NOT NULL` → "en proceso" (amarillo); cosechado → azul.
Query: JOIN a `sitio` y `organizacion` para traer `s.nombre AS sitio` y `o.nombre AS organizacion`.

**Pestaña "Cosecha"** — tabla de lotes de cosecha. Sin link a detalle. Columnas: variedad, organización (hidden lg), sitio (hidden md), lote, fecha cosecha, peso fresco kg, peso seco kg, humedad % (hidden md), método (hidden lg).
Query: JOIN completo `lote_cosecha → lote_cultivo → ciclo_cultivo → sitio → organizacion`, JOIN `ciclo_cultivo → cultivar`.

El router pasa `lotes_cultivo`, `lotes_cosecha` y `lotes_semilla` al template. Las pestañas usan `x-show` + `style="display:none"` en las inactivas para evitar flash.

### GET `/registro-operativo/` — Registro operativo
**Estado:** implementado. Sin tabs — tabla directa con pills de filtro client-side.

Log cronológico unificado de todos los eventos del sistema. 6 fuentes combinadas con UNION ALL, ordenadas por fecha DESC: Siembra, Cosecha, Resultado laboratorio, Tratamiento, Nuevo lote, Ingreso de germoplasma (antes "Compra semillas" — el tipo almacenado en DB sigue siendo `descarte` en `movimiento_semilla.tipo`, el label cambió solo en la query SQL del router). Columnas: fecha (dd/mm/aaaa), tipo (badge coloreado por tipo), descripción (truncada 80 chars), organización (hidden md), Hash SHA-256 12 chars (hidden lg), Verificar BFA (hidden lg). Nota BFA al pie. Total en demo: ~38 registros.

**Pills de filtro:** Todos | Nuevo lote | Cosecha | Tratamiento | Siembra | Resultado lab. | Ingreso de germoplasma. Filtrado client-side vía JS puro (`data-tipo` en cada `<tr>`). Una sola pill activa, estilo: activa=`bg-green-400 text-gray-900`, inactiva=`border border-gray-600 text-gray-400`. Badge "Ingreso de germoplasma": `bg-purple-900 text-purple-300 border border-purple-700`.

**Técnico:** `_fmt_fecha()` en `registro.py` convierte 'YYYY-MM-DD...' → 'dd/mm/aaaa'.

### GET `/registro-institucional/` — Registro Institucional
**Estado:** implementado.

Hitos institucionales reales de Canndico (2021–2025). 28 hitos con IDs fijos (`hit-AAAA-NNN`). Tabla `hito_regulatorio` filtrada a tipos institucionales: Convenio, Financiamiento, Solicitud, Autorización, Registro, Informe, Operativo, Logística, Laboratorio.

**Pills de filtro (Alpine.js):** Todos / Regulatorio / Convenio / Financiamiento / Operativo / Laboratorio. Regulatorio agrupa: Solicitud, Autorización, Registro, Informe. Operativo agrupa: Operativo, Logística.

**Acordeón por año** (Alpine.js x-collapse): años en orden descendente (2025 → 2021), primero abierto. Columnas: FECHA | CATEGORÍA (badge coloreado) | ORGANISMOS (hidden md) | EXPEDIENTE (hidden lg) | DESCRIPCIÓN | HASH 12 chars (hidden lg) | VERIFICAR BFA (hidden lg).

**Badges por categoría:** Regulatorio (Solicitud/Autorización/Registro/Informe) → verde | Convenio → azul | Financiamiento → amber | Operativo/Logística → gris | Laboratorio → violeta.

**Nota BFA** al pie de página. `_fmt_fecha()` reutilizada del módulo registro.py.

**Datos en demo:** 28 hitos 2021–2025. Hitos con lote vinculado: hit-2024-002, hit-2024-009 (lc-n01-c1qcbd-001); hit-2025-005, hit-2025-007 (lc-n02-aromito-001).

### GET `/trazabilidad/semillas/{id}` — Detalle de lote de semilla
**Estado:** implementado.

`{id}` es UUID (TEXT). Devuelve 404 si no existe. Secciones:

- **Header:** código lote, badge de estado, variedad, organización, stock actual destacado (green si > 0, red si ≤ 0).
- **4 tarjetas de resumen:** stock inicial, stock actual, fecha adquisición, fecha vencimiento estimada.
- **Card de condiciones de almacén:** descripción, temperatura objetivo, HR objetivo, proveedor.
- **Tabla "Historial de movimientos":** fecha, tipo (badge: siembra=verde, descarte=rojo, ajuste=amarillo, transferencia/ingreso=azul), cantidad (+verde/-rojo), lote cultivo vinculado (hidden md), usuario (hidden lg), motivo truncado a 70 chars. Row click en filas de tipo `siembra` → `/trazabilidad/{lote_cultivo_id}/trazabilidad`.
- **Acordeón "Eventos de germinación"** (abierto por defecto, `x-collapse`): fecha siembra, fecha evaluación (hidden md), sembradas, germinadas, descartadas (hidden md), días germinación (hidden md), tasa real % (verde si ≥ 85%, rojo si < 85%), lote cultivo (link, hidden lg).

**Datos cargados:** 4 lotes de Canndico SRL (C1-QCBD, Deep Mandarine, Jagg Kush, Original Amnesia). Cada lote tiene 3 movimientos (1 descarte + 2 siembras) y 2 eventos de germinación. Stock inicial 80–150, stock actual 56–119.

**Umbral tasa germinación:** 85% (hardcoded). Todos los eventos demo están por debajo → muestran rojo, lo que ilustra la trazabilidad de lotes con bajo rendimiento.

### GET `/trazabilidad/{id}/trazabilidad` — Trazabilidad de lote
**Estado:** implementado.

`{id}` es UUID (TEXT). Devuelve 404 si no existe. Línea de tiempo vertical CSS-puro (sin JS) con 5 nodos:

- **P — Propagación:** tipo, proveedor, código de lote, fecha adquisición, condiciones de almacén.
- **C — Ciclo de cultivo:** nombre, fechas inicio/fin, estado (badge), sitio.
- **L — Lote:** nombre, fecha cosecha planificada, notas. Tabla de plantas con columnas: código_tag, zona, estado (badge), etapa fenológica, fechas ingreso/egreso, **Lab** (badge "Ver" si tiene resultado validado, "—" si no), **Genómica** (link a `/genomica/{muestra_id}` si tiene análisis, "—" si no). La query de plantas incluye `p.id` para lookup O(1) contra los sets `plantas_con_lab` y `plantas_con_genomica`.
- **H — Cosecha:** fecha, método, peso fresco, peso seco, humedad, peso trim, notas. Si no existe: badge "pendiente".
- **A — Análisis de laboratorio:** una sub-sección por muestra con código, tipo tejido, fecha, estado (badge). Si está analizada, tabla de analitos separada en cannabinoides y terpenos.

Al pie del timeline, sección adicional "Hitos regulatorios" — tabla con los hitos del lote o de su ciclo de cultivo. Solo se renderiza si `hitos_lote` tiene registros.

**Nota técnica:** `plantas_con_lab` es un `set` de `planta.id`. `plantas_con_genomica` es un `dict` `{planta.id: muestra.id}`. La clave del dict de muestras se llama `analitos` (no `items`) para evitar colisión con `.items()` en Jinja2.

### GET `/perfiles-metabolicos/perfil` — Perfil metabólico
**Estado:** implementado.

Tres secciones:

- **Resumen de muestras:** tabla con código de laboratorio, tipo de tejido, estado (badge: analizada=verde, recibida=amarillo, enviada=gris), lote de origen, laboratorio, fecha de análisis. Incluye todas las muestras (con y sin resultado).
- **Perfil de cannabinoides:** gráfico de barras Chart.js, una barra por lote. Solo analitos en `%m/m` (THC, CBD, CBG) — THCA/CBDA están en `mg/g` y no son comparables en el mismo eje. Valores promediados entre las 2 muestras por lote. Debajo del gráfico, tabla complementaria con THCA/CBDA en mg/g.
- **Perfil de terpenos:** gráfico de barras Chart.js con el mismo patrón. Todos los terpenos están en `%m/m`.

Colores de gráfico: `#4ade80` (Lote A — Pampa CBD), `#60a5fa` (Lote A — Norte Kush).

**Datos para Chart.js:** serializados con `json.dumps()` en el router y pasados como `{{ datos_cannabinoides | safe }}` / `{{ datos_terpenos | safe }}` en el template. Sin fetch ni HTMX para los gráficos.

**Agregación:** función `_construir_datos_grafico()` en el router agrupa por `(lote_nombre, analito)`, promedia los valores de múltiples muestras y filtra por unidad. Retorna JSON listo para Chart.js.

**Layout de gráficos:** dos gráficos (cannabinoides y terpenos) en `grid grid-cols-1 lg:grid-cols-2 gap-6`. Canvas `h-72 relative` con `maintainAspectRatio: false`.

### GET `/ambiente/` — Dashboard ambiental
**Estado:** implementado.

Zona fija: `Invernadero 2 — Floración` (zona con lecturas en el demo, 603 lecturas). Métricas disponibles: `temperatura_c`, `hr_pct`, `co2_ppm` (201 lecturas c/u). `vpd_kpa` no tiene datos en esta zona.

Cuatro secciones:

- **Tarjetas de última lectura:** 4 cards (Temperatura, Humedad Relativa, VPD, CO₂). VPD: si no hay datos → muestra "Sin datos" en `text-gray-500`, borde gris (sin alerta). Si hay datos: borde/color amarillo solo si está fuera del rango óptimo 0.8–1.4 kPa. CO₂: amarillo si > 1500 ppm.
- **Tres gráficos en grid responsive** `grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6`: Temp+HR | CO₂ | VPD (en ese orden).
  - Temp+HR: líneas, eje Y doble — temperatura `#f87171` (izq.), HR% `#60a5fa` (der.). `interaction: {mode: 'index'}`.
  - CO₂: línea con fill (`#a78bfa`).
  - VPD: si hay datos → líneas con dos datasets de referencia punteados (mín 0.8 kPa amarillo, máx 1.4 kPa naranja). Si no hay datos → texto "Sin datos disponibles" centrado en `h-64`, sin canvas.
- **Tabla de dispositivos:** modelo, tipo, número de serie, fecha de calibración. Columnas extra ocultas en móvil.

**Técnico:** `vpd_sin_datos` (bool) calculado en `ambiente.py` y pasado al template. El gráfico VPD solo se inicializa en JS si `not vpd_sin_datos`. Timestamps formateados a `'YYYY-MM-DD HH:MM'` en Python. Labels del eje X compartidos. Canvas `h-64 relative`, `maintainAspectRatio: false`.

---

## Diseño visual

- **Nombre visible de la app:** "Canndico" / "CannRecord". Todos los `{% block titulo %}` usan `— Canndico`. El pie del sidebar muestra `CannRecord v0.1 · Beta`.
- **Paleta:** fondo `gray-950`, cards `gray-900`, acentos `green-400` / `green-900`
- **Tipografía:** sans-serif del sistema, monospace para códigos de muestra
- **Layout:** sidebar fijo 220px a la izquierda + área de contenido con `max-w-7xl mx-auto` (centrada en pantallas > 1280px, `p-6` de padding)
- **Responsive:** mobile-first, grid de 2 columnas en móvil / 4 en desktop para tarjetas
- **Sin librerías de componentes** — HTML + clases Tailwind directo
- **Gráficos Chart.js:** `responsive: true`, `maintainAspectRatio: false` en todos. Alturas fijas via Tailwind (`h-72` en laboratorio, `h-64` en ambiente). Grid `grid-cols-1 lg:grid-cols-2 gap-6` para mostrar dos gráficos en paralelo en desktop.

### Convenciones de color de badges de estado

| Color | Uso | Clases Tailwind |
|---|---|---|
| **verde** (`green-900/300/700`) | Estado activo/positivo: `analizada`, `activa`, `aprobado`, `validado`, `en curso` | `bg-green-900 text-green-300 border border-green-700` |
| **azul** (`blue-900/300/700`) | Estado finalizado neutro: `cosechada` (planta), `cosechado` (lote), `recibida` (muestra en trazabilidad) | `bg-blue-900 text-blue-300 border border-blue-700` |
| **amarillo** (`yellow-900/300/700`) | Estado intermedio: `pendiente`, `preliminar`, `en proceso`, `enviada`, quimiotipo mixto | `bg-yellow-900 text-yellow-300 border border-yellow-700` |
| **rojo** (`red-900/300/700`) | Estado negativo: `rechazado`, `descartada`, quimiotipo tipo_i | `bg-red-900 text-red-300 border border-red-700` |
| **naranja** (`orange-900/300/700`) | Estado de atención: `observado` | `bg-orange-900 text-orange-300 border border-orange-700` |
| **gris** (`gray-700/300/600`) | Estado sin semántica clara: `enviada` (muestra en perfil analítico) | `bg-gray-700 text-gray-300 border border-gray-600` |

**Paleta de la app:** `gray-950` / `gray-900` / `green-400`. No se agrega ningún color de acento adicional.

### Convención de navegación en tablas

Las filas de tabla con destino de detalle usan `onclick` en el `<tr>`. No hay columna separada "Ver →":

```html
<tr class="hover:bg-gray-800 cursor-pointer transition-colors"
    onclick="window.location.href='/ruta/{{ item.id }}'">
  <td class="px-5 py-3 font-mono text-xs text-gray-200">{{ item.codigo }}</td>
  ...
</tr>
```

- El `<tr>` tiene `onclick`, `hover:bg-gray-800`, `cursor-pointer`
- El identificador de la fila es texto plano (sin `<a>`)
- Se aplica en: Trazabilidad (lotes), Fenotipos (código_tag), Genética varietal (muestra), Cultivares detalle > Lotes y Genómica
- No aplica en tablas puramente informativas sin detalle asociado, ni en layouts de cards

---

## Convenciones del código

- Todo nombre de variable, función, clase, comentario y string de interfaz: **en español**
- Nombres de archivos y carpetas: **en español**
- Excepción: imports, nombres de librerías, convenciones Python (`self`, `__init__`, etc.)
- `TemplateResponse` usa la nueva API de Starlette 1.0: `(request, "template.html", contexto_dict)`
- `DB_PATH` usa path absoluto basado en `__file__` para ser agnóstico al working directory

---

## Datos del demo (resumen)

| Entidad | Total | Canndico SRL | CEIS / NISOR |
|---|---|---|---|
| Organizaciones | 3 | 1 | 2 (CEIS + NISOR) |
| Sitios | 2 | 1 (INTA Oliveros) | 1 (Laguna Paiva, NISOR) |
| Zonas | 7 | 7 (Inv1, Inv2 + sectores, Exterior) | 0 |
| Cultivares | 5 | 5 (C1-QCBD, Aromito, Jagg Kush, Deep Mandarine, Original Amnesia) | — |
| Quimiotipos | 5 | 5 | — |
| Aliases | 6 | 6 | — |
| Fuentes de propagación | 5 | 5 | — |
| Plantas | 75 | 75 (todas cosechadas) | 0 |
| Ciclos de cultivo | 3 | 3 (N-01, EX-01, N-02) | 0 |
| Lotes de cultivo | 5 | 5 | 0 |
| Lotes de cosecha | 5 | 5 | 0 |
| Muestras (flor, HPLC-UV) | 5 | 5 | 0 |
| Resultados de laboratorio | 5 | 5 (todos validados) | 0 |
| Ítems de resultado (analitos) | 45 | 45 (9 por muestra: 4 canabin. + 5 terpenos) | — |
| Hitos regulatorios | 4 | 4 (SENASA) | 0 |
| Dispositivos sensor | 3 | 3 (SHT31, SCD40, Davis) | 0 |
| Lecturas ambientales | 1.491 | 1.491 | 0 |
| Eventos de tratamiento | 14 | 14 | 0 |
| Usuarios | 2 | 2 (Fernando, Lucas) | — |
| Lotes de semilla | 1 | 1 (Aromito, NISOR SRL) | — |
| Movimientos de semilla | 2 | 2 (siembra + descarte) | — |
| Eventos de germinación | 1 | 1 (N-02, 94.4%) | — |

**Canndico SRL es la única organización con datos operacionales en esta DB.**
Ciclos reales: N-01 (C1-QCBD invernadero, 505 plantas, 2024), EX-01 (exterior mixto, 40+40 plantas, 2024-2025), N-02 (Aromito + C1-QCBD invernadero, 472+28 plantas, 2025).

**Zona ambiental de invernadero:** `Invernadero 2 — Floración` (ZONA_INV2) — SHT31-D (temp+HR) + SCD40 (CO₂). 1 lectura cada 48 h. Cubre N-01 (2024-02-02 a 2024-12-18) y N-02 (2025-03-15 a 2025-06-05).

**Zona ambiental exterior:** `Predio Exterior` (ZONA_EXTERIOR) — Davis Vantage Pro 2 (temp+HR). 1 lectura cada 6 h. Solo durante EX-01 (2024-10-01 a 2025-01-20).

---

### GET `/genetica-varietal/` — Lista de análisis de genética varietal
**Estado:** implementado.

Tabla con todos los análisis WGS/GBS registrados. Columnas: muestra (código laboratorio), planta (código_tag), variedad, fecha, tipo de análisis, cobertura promedio, quimiotipo inferido (badge coloreado), link al detalle.

### GET `/genetica-varietal/{muestra_id}` — Detalle de análisis genético varietal (SAR1053)
**Estado:** implementado.

`{muestra_id}` es el UUID de la muestra vinculada. Devuelve 404 si no existe análisis para esa muestra. Secciones:

- **Header:** variedad, planta, fecha análisis, secuenciador, genoma de referencia (referencia: `Jamaican Lion Mother GCA_012923435.1`), tipo de análisis. Link "Explorar datos genómicos →" (`/bioinformatica/`, misma pestaña, `text-green-400 hover:text-green-300`, ícono flecha derecha) debajo de los metadatos.
- **4 tarjetas de resumen:** sexo inferido (con Y-Ratio), quimiotipo inferido (con descripción), heterocigosidad %, cobertura promedio, total variantes con conteo de codificantes.
- **Cobertura de genes:** tabla con nombre_gen, contig, posición, cobertura promedio, badge presente/ausente. THCAS en rojo (ausente), CBDAS/CBCAS en verde (presentes). Nota de interpretación del quimiotipo al pie.
- **Variantes en genes de interés:** tabla agrupada por gen con posición, cambio nucleótido (HGVS), cambio proteína, tipo variante, badge de impacto (alto/moderado/bajo). 25 variantes en 8 genes.
- **Similitud genética:** card con variedad de referencia (BigE), nivel de similitud (moderada), método y notas.
- **Métricas de secuenciación:** grid con bases secuenciadas, cobertura promedio/mediana, contenido GC, genes analizados, genes sin cobertura, cobertura baja, variantes únicas %.

**Datos cargados:** análisis SAR1053 (C1-QCBD, INTA Oliveros, WGS Illumina MiSeq, feb 2023). 19 genes de cobertura, 25 variantes en 8 genes (PKSA-3b, EMF1-2, PKSB-3, OAC-1, EMF2, ELF3, AAE1-3).

---

## Módulo genómico — Estructura de tablas

Las 7 tablas genómicas se inicializan automáticamente al arrancar la app (`inicializar_schema_genomico()` en `base_datos.py`, llamada desde `main.py`).

### analisis_genomico
Metadatos del run de secuenciación. 1 registro (SAR1053).
Referencia vía `muestra_id` → `muestra`. Los demás resultados referencian a esta tabla.

### resultado_sexo
Y-Ratio y sexo inferido. 1 registro. Método: cociente lecturas mapeadas a contigs del cromosoma Y / total lecturas.

### resultado_quimiotipo_genomico
Quimiotipo inferido por cobertura de genes sintetasas (THCAS/CBDAS/CBCAS). 1 registro. Tipo III para SAR1053.

### resultado_diversidad
Heterocigosidad, conteo total de variantes y desglose por tipo. 1 registro.

### cobertura_gen
Cobertura por gen de interés agrocomercial. 19 genes (cannabinoides, terpenos, florecimiento, PKS, patógenos, edestinas, AAE).

### variante_gen_interes
25 variantes en genes con impacto en caracterización agronómica. Campos HGVS: cambio nucleótido y proteína.

### resultado_similitud_genomica
Similitud genética con variedades de referencia. 1 registro: BigE (Tipo II), similitud moderada.

---

---

## Módulo semillas — Estructura de tablas

Las 3 tablas y 1 vista del módulo semillas se inicializan automáticamente al arrancar (`inicializar_schemas()` en `base_datos.py`, que aplica `schema_semillas.sql`).

### lote_semilla
Lote de semillas certificado. 4 registros (uno por variedad de Canndico SRL).
Campos clave: `cultivar_id`, `org_id`, `sitio_id`, `codigo_lote`, `stock_inicial`, `estado` (activo/agotado/vencido/cuarentena), `temperatura_almacen_c`, `humedad_almacen_pct`, `fecha_vencimiento_est`.

### movimiento_semilla
Transacciones de stock: ingreso, siembra, descarte, transferencia, ajuste. 12 registros.
Campos clave: `lote_semilla_id`, `tipo`, `cantidad` (positivo para entradas, negativo para salidas), `lote_cultivo_id` (solo en tipo=siembra).
Stock actual = `lote_semilla.stock_inicial + SUM(movimiento_semilla.cantidad)`.

### evento_germinacion
Resultado de una bandeja de germinación asociada a un movimiento de siembra. 8 registros.
Campos clave: `movimiento_semilla_id`, `lote_cultivo_id`, `semillas_sembradas`, `semillas_germinadas`, `tasa_germinacion_real`.

### Vista stock_semilla
Vista SQLite (no materializada) que resume stock_actual por lote. Útil para consultas simples de inventario.

---

## Módulos fuera del alcance del demo actual

Las siguientes tablas existen en la DB pero no tienen pantallas implementadas ni planificadas para el demo:
- `panel_marcadores`, `perfil_marcadores`, `comparacion_identidad` — módulo de identidad varietal por marcadores
- `evento_tratamiento` — registro agronómico detallado
- `membresia_organizacion` — gestión de roles/usuarios
