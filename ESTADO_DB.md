# ESTADO_DB.md — Estado de la Base de Datos

> Generado: 2026-05-28  
> Base: `cannabis_demo.db` (840 KB)  
> Motor: SQLite

---

## 1. Resumen ejecutivo

| Ítem | Valor |
|---|---|
| Tablas totales en DB | 35 |
| Vista | 1 (`stock_semilla`) |
| Índices explícitos | 11 |
| Registros totales estimados | ~2.400 |
| Integridad referencial | ✅ Sin errores detectados |
| Coherencia schema ↔ DB | ⚠️ Divergencias (ver §4) |

---

## 2. Arquitectura del schema

El esquema está **fragmentado en cuatro archivos SQL**. El archivo principal define la base, y los tres adicionales extienden sin modificar tablas existentes:

| Archivo | Tablas que define | Estado |
|---|---|---|
| `schema.sql` | 23 tablas base | ✅ Todas presentes en DB |
| `schema_fenotipos_regulatorio.sql` | `observacion_fenotipica`, `hito_regulatorio` + 2 índices | ✅ Presentes |
| `schema_genomico.sql` | `analisis_genomico`, `resultado_sexo`, `resultado_quimiotipo_genomico`, `resultado_diversidad`, `cobertura_gen`, `variante_gen_interes`, `resultado_similitud_genomica` + 2 índices | ✅ Presentes |
| `schema_semillas.sql` | `lote_semilla`, `movimiento_semilla`, `evento_germinacion` + vista `stock_semilla` + 2 índices | ✅ Presentes |

**Problema:** `schema.sql` no incluye los schemas adicionales. No existe un script maestro que aplique los cuatro archivos en orden. Para recrear la DB desde cero habría que ejecutarlos manualmente en secuencia.

---

## 3. Tablas — detalle completo

### 3.1 Capa organizacional

#### `organizacion` — 3 filas
| Columna | Tipo | Notas |
|---|---|---|
| id | TEXT PK | UUID |
| nombre | TEXT | |
| pais | TEXT | |
| region | TEXT | |
| plan | TEXT | CHECK: demo/basico/profesional/enterprise |
| creado_en | TEXT | ISO 8601 |

**Datos:** BioSeed Argentina SRL (Santa Fe), Canndico SRL (Santa Fe), Kannapedia (Buenos Aires). Las tres en plan `profesional`.

#### `sitio` — 3 filas
| Columna | Tipo | Notas |
|---|---|---|
| id | TEXT PK | |
| org_id | TEXT FK → organizacion | |
| nombre | TEXT | |
| tipo | TEXT | CHECK: indoor/greenhouse/outdoor |
| direccion | TEXT | |
| latitud / longitud | REAL | |
| creado_en | TEXT | |

**Datos:** Instalación Oliveros (indoor, BioSeed), EEA INTA Oliveros (outdoor, Canndico), Parque Industrial Independencia Pergamino (outdoor, Kannapedia).

#### `zona` — 17 filas
Jerarquía: sala → sector → banco (BioSeed indoor) / campo → bloque (Canndico outdoor).  
Niveles presentes: `sala` (2), `sector` (4), `banco` (5), `campo` (2), `bloque` (4).  
Sitio de Kannapedia (Pergamino) **no tiene zonas cargadas** — solo hay zonas para BioSeed y Canndico.

---

### 3.2 Capa biológica

#### `cultivar` — 8 filas
| Columna | Tipo | Notas |
|---|---|---|
| id | TEXT PK | |
| org_id | TEXT FK | |
| nombre_canonico | TEXT | |
| nombre_criador | TEXT | |
| url_criador | TEXT | |
| notas | TEXT | |
| creado_en | TEXT | |
| **extra** | **TEXT** | ⚠️ No está en schema.sql |

**Cultivares:**
- BioSeed: Pampa CBD (Tipo III), Norte Kush (Tipo I)
- Canndico: C1-QCBD (Tipo III), Deep Mandarine (Tipo II), Original Amnesia (Tipo I), Purple Kush (Tipo I)
- Kannapedia: Aromito (Tipo III), Jagg Kush (Tipo I)

#### `alias_cultivar` — 11 filas
Todos los cultivares tienen al menos un alias. Fuentes: `mercado` (8), `regulatorio` (2), `criador` (1).

#### `quimiotipo_cultivar` — 10 filas
Todos los cultivares tienen quimiotipo definido. Norte Kush tiene dos entradas (Tipo I con rangos distintos — probable duplicado o dos fenotipos documentados).

#### `fuente_propagacion` — 7 filas
Tipos: `planta_madre` y `lote_esqueje`. Campo `extra` contiene JSON con metadata específica del tipo.

#### `planta` — 80 filas
| Estado | Etapa | Cantidad |
|---|---|---|
| activa | floracion | 20 |
| activa | pre_floracion | 14 |
| cosechada | cosechada | 46 |

Las 80 plantas corresponden a sitios BioSeed (indoor) y Canndico (outdoor).  
**Kannapedia no tiene plantas cargadas.**

---

### 3.3 Capa operacional

#### `ciclo_cultivo` — 4 filas
| Nombre | Estado | Inicio | Fin |
|---|---|---|---|
| Ciclo A — Pampa CBD / Norte Kush Q4-2024 | completado | 2024-10-01 | 2025-02-15 |
| Ciclo B — Pampa CBD / Norte Kush Q1-2025 | activo | 2025-03-01 | — |
| Canndico INTA — Q3/Q4 2024 | completado | 2024-09-01 | 2025-01-31 |
| Canndico INTA — Q1/Q2 2025 | activo | 2025-03-15 | — |

#### `lote_cultivo` — 12 filas
Columna `hash_contenido` presente en DB, **no está en schema.sql**.  
6 lotes completados (con `fecha_cosecha_real`), 6 activos (en curso).

#### `lote_cultivo_planta` — 80 filas
Tabla de unión planta ↔ lote. Cubre las 80 plantas.

#### `lote_cosecha` — 6 filas
Solo los lotes completados tienen cosecha. Pesos registrados:

| Lote | Fresco (kg) | Seco (kg) | HR% |
|---|---|---|---|
| Pampa CBD (BioSeed) | 14.2 | 3.1 | 9.4 |
| Norte Kush (BioSeed) | 11.8 | 2.6 | 10.1 |
| C1-QCBD (Canndico) | 38.5 | 8.2 | 10.2 |
| Original Amnesia (Canndico) | 29.4 | 6.1 | 11.0 |
| Deep Mandarine (Canndico) | 24.8 | 5.3 | 10.8 |
| Jagg Kush (Canndico) | 18.2 | 3.9 | 10.5 |

Columna `hash_contenido` presente en DB, **no está en schema.sql**.

---

### 3.4 Capa analítica

#### `muestra` — 18 filas
| Estado | Cantidad |
|---|---|
| analizada | 13 |
| recibida | 3 |
| enviada | 2 |

Tipos de tejido: `flor` (15), `hoja` (3 — para genómica).  
Todas con `codigo_laboratorio` asignado. Sin muestras huérfanas (todas tienen planta_id o lote_cosecha_id).

#### `resultado_laboratorio` — 10 filas
Todos del laboratorio **LabCannabis Rosario**, método **HPLC-UV**, estado **validado**.  
⚠️ Solo hay resultados para muestras de BioSeed (4) y Canndico (6). Las muestras `recibida` y `enviada` del Ciclo B aún no tienen resultado.  
Columna `hash_contenido` presente en DB, **no está en schema.sql**.

#### `item_resultado_laboratorio` — 89 filas
Solo dos categorías cubiertas:
- **canabinoide** (5 analitos únicos): THC, CBD, CBG, THCA, CBDA
- **terpeno** (7 analitos únicos): Mirceno, Limoneno, Linalool, β-Cariofileno, α-Pineno, Terpinoleno, Fenchol

⚠️ Las categorías `contaminante`, `metal_pesado`, `pesticida` y `microbiologico` están definidas en el schema pero **no tienen datos**. Esto es correcto para el demo (solo resultados de identidad química), pero es una limitación si se quiere mostrar perfil completo.

---

### 3.5 Capa ambiental

#### `dispositivo_sensor` — 3 filas
| Tipo | Modelo | Activo |
|---|---|---|
| temp_hr | SHT31-D | ✅ |
| co2 | SCD40 | ✅ |
| temp_hr | Davis Vantage Pro 2 | ✅ |

#### `lectura_ambiental` — 850 filas
| Métrica | Filas | Unidad |
|---|---|---|
| temperatura_c | 250 | °C |
| hr_pct | 250 | % |
| vpd_kpa | 250 | kPa |
| co2_ppm | 100 | ppm |

**Rango temporal:** 2024-10-01 → 2024-12-10 (solo datos de Q4 2024).  
⚠️ **No hay datos ambientales para 2025.** Los ciclos activos (Q1/Q2 2025) no tienen lecturas.  
⚠️ Las métricas `par_umol`, `ec_ms`, `ph`, `humedad_suelo_pct` no tienen datos (definidas en schema, sin registros).

---

### 3.6 Capa de eventos / tratamientos

#### `evento_tratamiento` — 35 filas
| Tipo | Cantidad |
|---|---|
| nutricion | 13 |
| riego | 8 |
| ipm | 4 |
| conduccion | 3 |
| poda | 3 |
| cambio_luz | 2 |
| trasplante | 2 |

Columna `hash_contenido` presente en DB, **no está en schema.sql**.

---

### 3.7 Capa genómica

#### `analisis_genomico` — 1 fila
Un único análisis WGS (Whole Genome Sequencing), fecha 2023-02-07.  
Muestra: hoja de un cultivar de Kannapedia (SAR1053-GEN).  
Genoma referencia: Jamaican Lion Mother GCA_012923435.1.  
Cobertura promedio: 20.2x | Bases secuenciadas: ~47.6 Mb | GC: 38%.

#### Tablas de resultados genómicos — 1 fila cada una
- `resultado_sexo`: femenino, Y-ratio 0.022
- `resultado_quimiotipo_genomico`: tipo_iii inferido por cobertura de alelos sintetasa
- `resultado_diversidad`: 9.9M variantes, heterocigosidad 17.8%, variantes únicas 6.3%
- `resultado_similitud_genomica`: similitud moderada con variedad `BigE`

#### `cobertura_gen` — 19 filas
Genes de síntesis de cannabinoides y terpenos. Cubre CBDAS, THCAS, CBCAS, TPS1, PKSA, etc.

#### `variante_gen_interes` — 25 filas
Variantes detectadas en genes de interés. Tipos: missense, sinonima, frameshift, etc.

#### `panel_marcadores` — 1 fila
#### `perfil_marcadores` — 4 filas
#### `comparacion_identidad` — 2 filas

⚠️ **El módulo genómico está muy poco poblado** (1 análisis real). Es suficiente para el demo pero no representa un banco de datos de cultivares.

---

### 3.8 Módulo de semillas

#### `lote_semilla` — 4 filas
Cuatro lotes de semillas de Canndico (C1-QCBD, Original Amnesia, Deep Mandarine, Jagg Kush). Todos en estado `activo`.

#### `movimiento_semilla` — 12 filas
8 movimientos de `siembra` + 4 de `descarte`. No hay registros de `ingreso`, `transferencia` ni `ajuste`.

#### `evento_germinacion` — 8 filas
Tasas de germinación registradas para los lotes sembrados.

#### Vista `stock_semilla`
| Variedad | Stock inicial | Movimientos | Stock actual |
|---|---|---|---|
| C1-QCBD | 150 | -31 | 119 |
| Original Amnesia | 120 | -29 | 91 |
| Deep Mandarine | 100 | -24 | 76 |
| Jagg Kush | 80 | -24 | 56 |

---

### 3.9 Capa regulatoria

#### `hito_regulatorio` — 15 filas
| Tipo | Cantidad |
|---|---|
| autorizacion_cosecha | 4 |
| disposicion_producto | 4 |
| autorizacion_cultivo | 2 |
| inspeccion_establecimiento | 2 |
| muestreo_oficial | 1 |
| registro_variedad | 1 |
| resultado_analitico_thc | 1 |

Columna `hash_contenido` presente en DB, **no está en schema.sql**.

---

### 3.10 Capa de usuarios y membresías

#### `usuario` — 5 filas
| Nombre | Email | Org |
|---|---|---|
| Valentina Crespo | admin@bioseed.ar | BioSeed |
| Nicolás Ferreyra | lab@bioseed.ar | BioSeed |
| Rodrigo Villanueva | campo@bioseed.ar | BioSeed |
| Fernando Orti | admin@canndico.net | Canndico |
| Lucas Pereyra | campo@canndico.net | Canndico |

#### `membresia_organizacion` — 5 filas
Cada usuario en su org. **Kannapedia no tiene usuarios asignados.**

---

## 4. Divergencias schema ↔ DB

### 4.1 Columnas en DB no documentadas en ningún schema.sql

| Tabla | Columna extra | Tipo |
|---|---|---|
| `cultivar` | `extra` | TEXT (JSON) |
| `evento_tratamiento` | `hash_contenido` | TEXT |
| `lote_cosecha` | `hash_contenido` | TEXT |
| `lote_cultivo` | `hash_contenido` | TEXT |
| `hito_regulatorio` | `hash_contenido` | TEXT |
| `resultado_laboratorio` | `hash_contenido` | TEXT |

La columna `hash_contenido` fue agregada por `seed_hashes.py` para integridad de datos. **No está en ningún schema.sql** — hay que agregarla o documentarla formalmente.

### 4.2 Tablas en DB pero sin schema.sql propio
Las 12 tablas de los módulos extendidos existen en la DB y tienen schemas adicionales (`schema_fenotipos_regulatorio.sql`, `schema_genomico.sql`, `schema_semillas.sql`), pero **`schema.sql` no las menciona ni las incluye**.

### 4.3 Tablas en schema.sql sin datos
Todas las tablas del schema base tienen al menos 1 registro, excepto:
- `perfil_marcadores`, `comparacion_identidad`, `panel_marcadores` — datos mínimos (demo genómico).

---

## 5. Scripts de generación e ingesta

| Script | Propósito | Estado |
|---|---|---|
| `seed_data.py` | Datos base: org, sitios, zonas, cultivares, plantas, ciclos, lotes, muestras, lab, ambiente | ✅ Ejecutado. No re-ejecutar (genera UUIDs nuevos) |
| `seed_canndico.py` | Datos específicos Canndico: ciclos INTA, lotes, plantas, cosechas, muestras, lab, tratamientos, hitos regulatorios | ✅ Ejecutado (reescritura con datos reales N-01/EX-01/N-02) |
| `seed_fenotipos.py` | Observaciones fenotípicas (480 registros) para BioSeed y Canndico | ✅ Ejecutado |
| `seed_genomica.py` | Análisis WGS de Kannapedia: analisis_genomico + 5 tablas de resultados | ✅ Ejecutado |
| `seed_semillas.py` | Lotes de semillas, movimientos y eventos de germinación de Canndico | ✅ Ejecutado |
| `seed_hashes.py` | Agrega columna `hash_contenido` a tablas clave y calcula hashes SHA-256 de contenido | ✅ Ejecutado. Genera columnas no declaradas en schema |
| `migrar_datos_reales.py` | Migración de datos reales (estructura pendiente de revisión) | ⚠️ No confirmado si fue ejecutado |
| `validar_db.py` | Validaciones de integridad: FKs, rangos de valores, coherencia entre tablas | ✅ Disponible (herramienta de diagnóstico) |

### Orden de ejecución para recrear la DB
```bash
# 1. Crear tablas base
sqlite3 cannabis_demo.db < schema.sql
sqlite3 cannabis_demo.db < schema_fenotipos_regulatorio.sql
sqlite3 cannabis_demo.db < schema_genomico.sql
sqlite3 cannabis_demo.db < schema_semillas.sql

# 2. Poblar datos (orden importante por FKs)
python seed_data.py        # org, sitios, cultivares, plantas, ciclos base
python seed_canndico.py    # datos Canndico
python seed_fenotipos.py   # observaciones fenotípicas
python seed_genomica.py    # análisis WGS
python seed_semillas.py    # módulo semillas
python seed_hashes.py      # hashes de integridad (ejecutar último)
```

---

## 6. Integridad de datos

| Chequeo | Resultado |
|---|---|
| lote_cosecha con lote_cultivo_id inválido | ✅ 0 |
| planta con zona_id inválido | ✅ 0 |
| muestra sin planta ni lote_cosecha | ✅ 0 |
| item_resultado_laboratorio con resultado inválido | ✅ 0 |
| lote_cosecha sin resultado_laboratorio | ✅ 0 |
| ciclos activos con fecha_fin seteada | ✅ 0 |

No se detectaron errores de integridad referencial. Los checks del schema base están correctamente aplicados.

---

## 7. Gaps y observaciones para el demo

| Área | Gap | Impacto |
|---|---|---|
| Ambiente | Datos solo hasta dic 2024; ciclos 2025 sin lecturas | Dashboard ambiental muestra datos del ciclo completado, no del activo |
| Lab | Solo canabinoides y terpenos; sin contaminantes, pesticidas, metales | Perfil analítico incompleto pero suficiente para demo |
| Genómica | 1 único análisis WGS (Kannapedia/Aromito) | Módulo genómico funciona como caso de uso único |
| Kannapedia | Sin zonas, sin plantas, sin usuarios | Org presente pero sin actividad — solo para mostrar multi-org |
| Schema | `hash_contenido` y `extra` no declarados en schema.sql | Riesgo si se regenera la DB desde schema.sql puro |
| Script maestro | No existe un `init_db.py` o Makefile que aplique los 4 schemas en orden | Riesgo operacional para onboarding o reset |
| Ambiente 2025 | Ciclos activos (Q1/Q2 2025) sin lecturas ambientales | La pantalla de ambiente del demo usa datos históricos |
| Métricas ambientales | Solo temperatura, HR, VPD, CO₂ — sin PAR, EC/pH, caudal, humedad_suelo | No limitante para el demo actual |
