# Estado actual de BioSeed — Cannabis Demo App

> Documento de referencia para onboarding de IAs colaboradoras.
> Refleja el estado real del código y la base de datos al momento de su última actualización.
> Actualizar este archivo cada vez que se modifique la app.

---

## Contexto general

**BioSeed** es una plataforma de banco de datos y bioinformática para *Cannabis sativa*.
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
├── cannabis_demo.db         # Base SQLite con datos fake ya cargados
├── schema.sql               # Esquema completo
├── seed_data.py             # Script que pobló la base (referencia)
├── ESTADO_APP.md            # Este archivo
└── cannabis_app/
    ├── main.py              # Instancia FastAPI, monta routers, ruta /
    ├── base_datos.py        # Conexión SQLite: get_db() con PRAGMA foreign_keys
    ├── modelos/
    │   ├── cultivar.py      # Schemas Pydantic (vacíos por ahora)
    │   ├── lote.py
    │   ├── laboratorio.py
    │   └── ambiente.py
    ├── routers/
    │   ├── cultivares.py    # /cultivares/*
    │   ├── lotes.py         # /lotes/*
    │   ├── laboratorio.py   # /laboratorio/*
    │   └── ambiente.py      # /ambiente/*
    ├── templates/
    │   ├── base.html        # Layout principal: navbar + bloque contenido
    │   ├── inicio.html      # Dashboard — IMPLEMENTADO
    │   ├── cultivares/
    │   │   ├── lista.html   # Placeholder
    │   │   └── detalle.html # Placeholder
    │   ├── lotes/
    │   │   ├── lista.html   # Placeholder
    │   │   └── trazabilidad.html # Placeholder
    │   ├── laboratorio/
    │   │   └── perfil_analitico.html # Placeholder
    │   └── ambiente/
    │       └── dashboard.html # Placeholder
    └── static/              # Vacío — todo via CDN
```

---

## Base de datos — Estructura de tablas

La DB usa UUIDs como TEXT para todas las PKs, excepto `lectura_ambiental` que usa INTEGER autoincremental.
Fechas como TEXT ISO 8601. JSON como TEXT serializado. Booleanos como INTEGER 0/1.

### organizacion
Organización propietaria de los datos. Hay 1 en el demo.

| Columna | Tipo | Notas |
|---|---|---|
| id | TEXT PK | UUID |
| nombre | TEXT NOT NULL | |
| pais | TEXT | |
| region | TEXT | |
| plan | TEXT NOT NULL | ej. `demo` |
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
Establecimiento físico. Hay 1 en el demo.

| Columna | Tipo | Notas |
|---|---|---|
| id | TEXT PK | |
| org_id | TEXT NOT NULL | FK → organizacion |
| nombre | TEXT NOT NULL | |
| tipo | TEXT NOT NULL | |
| direccion | TEXT | |
| latitud | REAL | |
| longitud | REAL | |
| creado_en | TEXT NOT NULL | |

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
- Salas: `Sala A — Vegetativo`, `Sala B — Floración`
- Sectores: A1, A2, B1, B2
- Bancos: 5 bancos distribuidos en sectores

### cultivar
Variedad genética de cannabis. 2 cultivares en el demo.

| Columna | Tipo | Notas |
|---|---|---|
| id | TEXT PK | |
| org_id | TEXT NOT NULL | FK → organizacion |
| nombre_canonico | TEXT NOT NULL | ej. `Pampa CBD`, `Norte Kush` |
| nombre_criador | TEXT | ej. `BioSeed Argentina` |
| url_criador | TEXT | |
| notas | TEXT | |
| creado_en | TEXT NOT NULL | |

### alias_cultivar
Nombres alternativos de un cultivar. 4 registros.

| Columna | Tipo | Notas |
|---|---|---|
| id | TEXT PK | |
| cultivar_id | TEXT NOT NULL | FK → cultivar |
| alias | TEXT NOT NULL | |
| fuente | TEXT NOT NULL | |

### quimiotipo_cultivar
Perfil químico esperado de un cultivar. 4 registros (2 por cultivar).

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
- **4 tarjetas:** total cultivares, plantas activas, lotes totales, lotes cosechados
- **Muestras por estado:** conteo agrupado por `enviada / recibida / analizada`
- **Últimos 5 resultados de laboratorio:** tabla con código de muestra, laboratorio, fecha y estado con badge de color
- **Temperatura por sala:** última lectura de `temperatura_c` por zona, con link a `/ambiente`

### GET `/cultivares/` — Lista de cultivares
**Estado:** implementado.

Cards, una por cultivar. Muestra:
- Nombre canónico y criador
- Badges por quimiotipo con color semántico: Tipo III/CBD → verde, Tipo II/Mixto → amarillo, Tipo I/THC → rojo
- Plantas activas / total (con `COUNT(DISTINCT)` para evitar duplicados por múltiples `fuente_propagacion`)
- Notas del cultivar
- Link a detalle

Query: usa subqueries correlacionadas para contar plantas sin duplicados. Quimiotipos se obtienen en consulta separada y se indexan en Python por `cultivar_id`.

### GET `/cultivares/{id}` — Detalle de cultivar
**Estado:** implementado.

`{id}` es UUID (TEXT). Devuelve 404 si no existe. Secciones:
- **Header:** nombre canónico, criador, notas
- **Quimiotipos:** tabla con tipo (badge con color), rango THC%, rango CBD%, notas. Columnas notas y fenología ocultas en móvil.
- **Aliases:** lista con alias y fuente (badge)
- **Plantas:** tabla con código_tag, zona, estado (badge: activa/cosechada/descartada), etapa fenológica, fecha plantación. Ordenadas por estado luego código. Columnas extra ocultas en móvil.

Join para plantas: `planta → fuente_propagacion → cultivar` (join necesario porque planta no tiene FK directa a cultivar).

### GET `/lotes/` — Lista de lotes
**Estado:** implementado.

Tabla con todos los lotes. Columnas: nombre, cultivar (del ciclo asociado), ciclo, cantidad de plantas, fecha cosecha (real si existe, planificada si no), estado con badge (en curso / cosechado), link a trazabilidad.
Badge de estado derivado de `fecha_cosecha_real`: NULL → "en curso" (verde), no NULL → "cosechado" (azul).

### GET `/lotes/{id}/trazabilidad` — Trazabilidad de lote
**Estado:** implementado.

`{id}` es UUID (TEXT). Devuelve 404 si no existe. Línea de tiempo vertical CSS-puro (sin JS) con 5 nodos:

- **P — Propagación:** tipo, proveedor, código de lote, fecha adquisición, condiciones de almacén. Fuente = primera `fuente_propagacion` del cultivar del ciclo, ordenada por `fecha_adquisicion`.
- **C — Ciclo de cultivo:** nombre, fechas inicio/fin, estado (badge), sitio.
- **L — Lote:** nombre, fecha cosecha planificada, notas. Tabla de plantas con código_tag, zona, estado (badge activa/cosechada/descartada), etapa fenológica, fechas ingreso/egreso.
- **H — Cosecha:** fecha, método, peso fresco, peso seco, humedad, peso trim, notas. Si no existe: badge "pendiente".
- **A — Análisis de laboratorio:** una sub-sección por muestra con código, tipo tejido, fecha, estado (badge). Si está analizada, tabla de analitos separada en cannabinoides y terpenos (nombre, valor, unidad). Si no hay cosecha: "Disponible después de la cosecha".

**Nota técnica:** la clave del dict de muestras se llama `analitos` (no `items`) para evitar colisión con el método `.items()` de dict Python en Jinja2.

### GET `/laboratorio/perfil` — Perfil analítico
**Estado:** implementado.

Tres secciones:

- **Resumen de muestras:** tabla con código de laboratorio, tipo de tejido, estado (badge: analizada=verde, recibida=amarillo, enviada=gris), lote de origen, laboratorio, fecha de análisis. Incluye todas las muestras (con y sin resultado).
- **Perfil de cannabinoides:** gráfico de barras Chart.js, una barra por lote. Solo analitos en `%m/m` (THC, CBD, CBG) — THCA/CBDA están en `mg/g` y no son comparables en el mismo eje. Valores promediados entre las 2 muestras por lote. Debajo del gráfico, tabla complementaria con THCA/CBDA en mg/g.
- **Perfil de terpenos:** gráfico de barras Chart.js con el mismo patrón. Todos los terpenos están en `%m/m`.

Colores de gráfico: `#4ade80` (Lote A — Pampa CBD), `#60a5fa` (Lote A — Norte Kush).

**Datos para Chart.js:** serializados con `json.dumps()` en el router y pasados como `{{ datos_cannabinoides | safe }}` / `{{ datos_terpenos | safe }}` en el template. Sin fetch ni HTMX para los gráficos.

**Agregación:** función `_construir_datos_grafico()` en el router agrupa por `(lote_nombre, analito)`, promedia los valores de múltiples muestras y filtra por unidad. Retorna JSON listo para Chart.js.

**Mobile:** gráficos dentro de `overflow-x-auto` + `min-w-[420px]` en el canvas wrapper para ser scrollables en pantallas pequeñas.

### GET `/ambiente/` — Dashboard ambiental
**Estado:** implementado.

Zona fija: `Sala B — Floración` (única zona con datos en el demo, 400 lecturas, 100 por métrica).

Cuatro secciones:

- **Tarjetas de última lectura:** 4 cards (Temperatura, Humedad Relativa, VPD, CO₂). VPD: borde/color amarillo si está fuera del rango óptimo 0.8–1.4 kPa. CO₂: amarillo si > 1500 ppm.
- **Gráfico Temperatura + HR:** líneas, eje Y doble — temperatura en °C a la izquierda (`#f87171`), HR% a la derecha (`#60a5fa`). `interaction: {mode: 'index'}` para tooltip cruzado.
- **Gráfico VPD:** líneas con dos datasets de referencia punteados (`borderDash: [6,4]`) — mínimo óptimo en amarillo (0.8 kPa) y máximo en naranja (1.4 kPa). Sin plugin annotation.
- **Gráfico CO₂:** línea con fill (`#a78bfa`).
- **Tabla de dispositivos:** modelo, tipo, número de serie, fecha de calibración. Columnas extra ocultas en móvil.

**Técnico:** timestamps formateados a `'YYYY-MM-DD HH:MM'` en Python antes de serializar. Labels del eje X compartidos (temperatura sincronizada con las otras métricas). Todos los gráficos: `responsive: true`, `maintainAspectRatio: false`, `h-64 min-w-[600px]` para scroll horizontal en móvil.

---

## Diseño visual

- **Paleta:** fondo `gray-950`, cards `gray-900`, acentos `green-400` / `green-900`
- **Tipografía:** sans-serif del sistema, monospace para códigos de muestra
- **Layout:** navbar horizontal fija arriba + área de contenido centrada con `max-w-7xl`
- **Responsive:** mobile-first, grid de 2 columnas en móvil / 4 en desktop para tarjetas
- **Sin sidebar** (solo navbar con links a las 4 secciones principales)
- **Sin librerías de componentes** — HTML + clases Tailwind directo

---

## Convenciones del código

- Todo nombre de variable, función, clase, comentario y string de interfaz: **en español**
- Nombres de archivos y carpetas: **en español**
- Excepción: imports, nombres de librerías, convenciones Python (`self`, `__init__`, etc.)
- `TemplateResponse` usa la nueva API de Starlette 1.0: `(request, "template.html", contexto_dict)`
- `DB_PATH` usa path absoluto basado en `__file__` para ser agnóstico al working directory

---

## Datos del demo (resumen)

| Entidad | Cantidad |
|---|---|
| Organizaciones | 1 |
| Sitios | 1 |
| Zonas | 11 (2 salas, 4 sectores, 5 bancos) |
| Cultivares | 2 (Pampa CBD, Norte Kush) |
| Plantas | 24 (10 activas, 14 cosechadas) |
| Lotes de cultivo | 4 (2 cosechados) |
| Lotes de cosecha | 2 |
| Muestras | 11 |
| Resultados de laboratorio | 4 |
| Ítems de resultado (analitos) | 34 |
| Lecturas ambientales | 400 |
| Eventos de tratamiento | 20 |
| Usuarios | 3 |

---

## Módulos fuera del alcance del demo actual

Las siguientes tablas existen en la DB pero no tienen pantallas implementadas ni planificadas para el demo:
- `panel_marcadores`, `perfil_marcadores`, `comparacion_identidad` — módulo de genómica/identidad varietal
- `evento_tratamiento` — registro agronómico detallado
- `membresia_organizacion` — gestión de roles/usuarios
