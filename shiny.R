# ============================================================
# BioSeed — Módulo Genómica
# Shiny app embebible vía iframe en la app principal FastAPI
# ============================================================

# --- Dependencias -----------------------------------------------------------
if (!require(DT))      { install.packages("DT");      library(DT)      }
if (!require(dplyr))   { install.packages("dplyr");   library(dplyr)   }
if (!require(plotly))  { install.packages("plotly");  library(plotly)  }
library(JBrowseR)
library(shiny)

# --- Configuración de URLs (ajustar según entorno) --------------------------

# Servidor de archivos: referencias FASTA y VCF de variantes
URL_ARCHIVOS <- "http://127.0.0.1:5002/deliver/download"

# Servidor de alineamientos BAM
URL_ALINEAMIENTOS <- "http://127.0.0.1:5003/download"

# Posición genómica inicial del browser al cargar
UBICACION_INICIAL <- "NC_044371.1:327,530..327,566"

# Archivo de variantes por defecto (TSV local)
ARCHIVO_VARIANTES <- "small_variants.tsv"

# ============================================================
# CSS — neutraliza Bootstrap de Shiny, aplica paleta BioSeed
# ============================================================
css_bioseed <- "
  /* Reset Bootstrap */
  body, .container-fluid, .navbar, .tab-content, .well,
  .sidebar, .main, .shiny-output-error { background: transparent !important; }

  /* Fondo general */
  body {
    background-color: #030712 !important;
    color: #f3f4f6 !important;
    font-family: ui-sans-serif, system-ui, sans-serif;
  }

  /* Navbar */
  .navbar { background-color: #111827 !important; border-bottom: 1px solid #1f2937 !important; }
  .navbar-default .navbar-nav > li > a,
  .navbar-default .navbar-brand {
    color: #9ca3af !important;
  }
  .navbar-default .navbar-nav > .active > a,
  .navbar-default .navbar-nav > .active > a:hover {
    color: #4ade80 !important;
    background-color: #1f2937 !important;
    border-bottom: 2px solid #4ade80;
  }

  /* Fila de selectores */
  .row { margin-left: 0; margin-right: 0; }
  .form-control, select {
    background-color: #1f2937 !important;
    color: #f3f4f6 !important;
    border: 1px solid #374151 !important;
    border-radius: 6px;
  }
  label { color: #9ca3af !important; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.05em; }

  /* Sidebar de filtros */
  .well {
    background-color: #111827 !important;
    border: 1px solid #1f2937 !important;
    border-radius: 8px !important;
  }
  .well h5 { color: #4ade80 !important; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.05em; margin-top: 1rem; }

  /* Checkboxes */
  .checkbox label { color: #d1d5db !important; font-size: 0.85rem; }
  input[type='checkbox'] { accent-color: #4ade80; }

  /* DataTable */
  .dataTables_wrapper, table.dataTable {
    background-color: #111827 !important;
    color: #f3f4f6 !important;
  }
  table.dataTable thead th {
    background-color: #1f2937 !important;
    color: #4ade80 !important;
    border-bottom: 1px solid #374151 !important;
    font-size: 0.75rem;
    text-transform: uppercase;
  }
  table.dataTable tbody tr { background-color: #111827 !important; color: #d1d5db !important; }
  table.dataTable tbody tr:hover { background-color: #1f2937 !important; }
  table.dataTable tbody tr.selected { background-color: #14532d !important; color: #4ade80 !important; }
  .dataTables_info, .dataTables_filter label, .dataTables_length label,
  .dataTables_paginate { color: #6b7280 !important; font-size: 0.8rem; }
  .paginate_button { color: #9ca3af !important; background: transparent !important; border: none !important; }
  .paginate_button.current { color: #4ade80 !important; font-weight: bold; }

  /* Títulos de sección */
  h4 { color: #e5e7eb !important; font-size: 0.9rem; text-transform: uppercase; letter-spacing: 0.05em; margin-bottom: 0.75rem; }

  /* Botón descarga */
  .btn-default {
    background-color: #1f2937 !important;
    color: #4ade80 !important;
    border: 1px solid #374151 !important;
    border-radius: 6px;
    font-size: 0.8rem;
  }
  .btn-default:hover { background-color: #374151 !important; }

  /* fileInput */
  .btn-file { background-color: #1f2937 !important; color: #9ca3af !important; border: 1px solid #374151 !important; }
  .form-control[type='file'] { color: #9ca3af !important; }

  /* Scrollbar */
  ::-webkit-scrollbar { width: 6px; height: 6px; }
  ::-webkit-scrollbar-track { background: #111827; }
  ::-webkit-scrollbar-thumb { background: #374151; border-radius: 3px; }
"

# ============================================================
# UI
# ============================================================
ui <- tagList(
  tags$head(tags$style(HTML(css_bioseed))),
  navbarPage(
    title = "",

    # Selectores globales (muestra y referencia)
    header = fluidRow(
      style = "padding: 8px 16px; background-color: #111827; border-bottom: 1px solid #1f2937;",
      column(
        width = 3,
        selectInput("muestra", "Muestra:",
          choices = list(
            "SAR1053 C1-QCBD"         = "sar1053",
            "SAR1054 Deep Mandarine"  = "sar1054",
            "SAR1055 Original Amnesia"= "sar1055",
            "SAR1056 Jagg Kush"       = "sar1056",
            "Muestra personalizada"   = "custom"
          )
        )
      ),
      column(
        width = 3,
        selectInput("referencia", "Referencia:",
          choices = list("CBDRx" = "CBDRx", "Jamaican Lion" = "JLion")
        )
      )
    ),

    # --- Tab 1: Genome Browser ----------------------------------------------
    tabPanel("Genome Browser",
      fluidRow(
        style = "margin: 0 4px;",
        JBrowseROutput("browserOutput")
      )
    ),

    # --- Tab 2: Variantes génicas -------------------------------------------
    tabPanel("Variantes génicas",
      fluidRow(
        # Panel de filtros
        sidebarPanel(
          width = 2,
          conditionalPanel(
            condition = "input.muestra == 'custom'",
            fileInput("archivo", "Archivo (CSV/TSV):")
          ),
          textInput("nombre_gen", "Gen:"),
          tags$h5("Consecuencia:"),
          checkboxInput("var_missense",            "Missense",           FALSE),
          checkboxInput("var_frameshift",          "Frameshift",         TRUE),
          checkboxInput("var_stop_gained",         "Stop Gained",        TRUE),
          checkboxInput("var_stop_loss",           "Stop Loss",          TRUE),
          checkboxInput("var_splice_region",       "Splice Region",      TRUE),
          checkboxInput("var_non_coding_exon",     "Non-coding Exon",    TRUE),
          checkboxInput("var_inframe_deletion",    "Inframe Deletion",   TRUE),
          checkboxInput("var_inframe_insertion",   "Inframe Insertion",  TRUE),
          tags$br()
        ),
        # Panel principal
        mainPanel(
          fluidRow(
            column(
              width = 5,
              h4("Distribución de consecuencias"),
              plotlyOutput("grafico_torta")
            ),
            column(
              width = 7,
              h4("Tabla de variantes"),
              dataTableOutput("tabla_variantes"),
              tags$br(),
              downloadButton("descarga", "Descargar CSV")
            )
          )
        )
      )
    )
  )
)

# ============================================================
# Server
# ============================================================
server <- function(input, output, session) {

  # Datos base — se reemplaza si se sube archivo personalizado
  variantes_base <- read.delim(ARCHIVO_VARIANTES)

  # --- Variantes filtradas --------------------------------------------------
  variantes_filtradas <- reactive({
    df <- variantes_base

    # Cargar archivo personalizado si se subió
    if (input$muestra == "custom") {
      inFile <- input$archivo
      if (!is.null(inFile)) {
        ext <- tools::file_ext(inFile$name)
        if (ext == "csv") {
          df <- read.csv(inFile$datapath)
        } else if (ext == "tsv") {
          df <- read.delim(inFile$datapath)
        } else {
          showModal(modalDialog(
            title = "Tipo de archivo inválido",
            "Cargar un archivo CSV o TSV.",
            easyClose = TRUE, footer = NULL
          ))
          return(NULL)
        }
      }
    }

    # Consecuencias seleccionadas
    consecuencias <- c()
    if (input$var_missense)           consecuencias <- c(consecuencias, "missense_variant")
    if (input$var_frameshift)         consecuencias <- c(consecuencias, "frameshift_variant")
    if (input$var_stop_gained)        consecuencias <- c(consecuencias, "stop_gained")
    if (input$var_stop_loss)          consecuencias <- c(consecuencias, "stop_loss")
    if (input$var_splice_region)      consecuencias <- c(consecuencias, "splice_region_variant")
    if (input$var_non_coding_exon)    consecuencias <- c(consecuencias, "non_coding_transcript_exon_variant")
    if (input$var_inframe_deletion)   consecuencias <- c(consecuencias, "disruptive_inframe_deletion", "conservative_inframe_deletion")
    if (input$var_inframe_insertion)  consecuencias <- c(consecuencias, "disruptive_inframe_insertion", "conservative_inframe_insertion")

    df[df$consequence %in% consecuencias, ]
  })

  # --- Tabla de variantes ---------------------------------------------------
  output$tabla_variantes <- renderDataTable({
    datatable(
      variantes_filtradas(),
      selection = "single",
      options = list(
        pageLength = 10,
        dom = "frtip",
        rowCallback = JS(
          'function(row, data, index) {
             $(row).on("click", function() {
               Shiny.setInputValue("fila_seleccionada", index + 1, {priority: "event"});
             });
           }'
        )
      )
    )
  })

  # --- Navegación tabla → browser ------------------------------------------
  observeEvent(input$fila_seleccionada, {
    req(input$fila_seleccionada)
    variante <- variantes_filtradas() %>% slice(input$fila_seleccionada)
    ubicacion <- paste0(variante$chrom, ":", variante$pos, "..", variante$pos)
    updateJBrowseR(session, location = ubicacion)
    # Cambiar al tab del browser para ver la navegación
    updateNavbarPage(session, inputId = "navbar", selected = "Genome Browser")
  })

  # --- Gráfico de torta de consecuencias ------------------------------------
  output$grafico_torta <- renderPlotly({
    df <- variantes_filtradas()
    conteo <- as.data.frame(table(df$consequence))
    colnames(conteo) <- c("consecuencia", "n")

    paleta <- c(
      "#4ade80", "#22c55e", "#16a34a", "#15803d",
      "#86efac", "#bbf7d0", "#dcfce7", "#6ee7b7"
    )

    plot_ly(
      conteo,
      labels  = ~consecuencia,
      values  = ~n,
      type    = "pie",
      textinfo     = "label+percent",
      textposition = "outside",
      marker  = list(
        colors = paleta[seq_len(nrow(conteo))],
        line   = list(color = "#030712", width = 2)
      )
    ) %>%
      layout(
        paper_bgcolor = "transparent",
        plot_bgcolor  = "transparent",
        font          = list(color = "#d1d5db", size = 11),
        margin        = list(l = 40, r = 40, t = 20, b = 20),
        showlegend    = FALSE
      ) %>%
      config(displayModeBar = FALSE)
  })

  # --- Descarga -------------------------------------------------------------
  output$descarga <- downloadHandler(
    filename = function() paste0("variantes-", Sys.Date(), ".csv"),
    content  = function(file) write.csv(variantes_filtradas(), file, row.names = FALSE)
  )

  # --- Genome Browser -------------------------------------------------------
  observe({
    req(input$referencia, input$muestra)

    ensamble <- assembly(
      paste0(URL_ARCHIVOS, "?tipo=references&reference=", input$referencia,
             "&file=", input$referencia, ".fasta"),
      bgzip = FALSE,
      alias = c("cs10")
    )

    pista_alineamientos <- track_alignments(
      paste0(URL_ALINEAMIENTOS, "?file=test.bam"),
      ensamble
    )

    pista_variantes <- track_variant(
      paste0(URL_ARCHIVOS, "?file=", input$muestra, ".vcf.gz"),
      ensamble
    )

    sesion_default <- default_session(
      ensamble,
      c(pista_variantes, pista_alineamientos)
    )

    output$browserOutput <- renderJBrowseR(
      JBrowseR(
        "View",
        assembly       = ensamble,
        tracks         = tracks(pista_alineamientos, pista_variantes),
        location       = UBICACION_INICIAL,
        defaultSession = sesion_default,
        theme          = theme("#4ade80", "#166534")   # verde BioSeed
      )
    )
  })
}

shinyApp(ui, server)
