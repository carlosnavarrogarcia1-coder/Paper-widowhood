#!/usr/bin/env Rscript

suppressPackageStartupMessages({
  library(data.table)
  library(didimputation)
  library(did)
  library(fixest)
  library(jsonlite)
})

options(warn = 1)
setFixest_notes(FALSE)
setFixest_nthreads(max(1, parallel::detectCores() - 1))

args0 <- commandArgs(trailingOnly = FALSE)
script_file <- sub("--file=", "", args0[grepl("^--file=", args0)])[1]
script_dir <- dirname(normalizePath(script_file, winslash = "/", mustWork = TRUE))
root <- normalizePath(file.path(script_dir, "..", ".."), winslash = "/", mustWork = TRUE)
viudedad_root <- normalizePath(file.path(root, "..", "viudedad"), winslash = "/", mustWork = TRUE)

panel_path <- file.path(viudedad_root, "outputs", "data", "event_panel_with_anticipability.rds")
if (!file.exists(panel_path)) stop("Missing viudedad event panel: ", panel_path)

table_dir <- file.path(root, "outputs", "tables", "share")
log_dir <- file.path(root, "outputs", "logs", "share")
html_path <- file.path(root, "docs", "share", "widowhood_official_estimators_comparison.html")
dir.create(table_dir, recursive = TRUE, showWarnings = FALSE)
dir.create(log_dir, recursive = TRUE, showWarnings = FALSE)
dir.create(dirname(html_path), recursive = TRUE, showWarnings = FALSE)

log_path <- file.path(log_dir, "official_estimators_event_studies.log")
sink(log_path, split = TRUE)
on.exit(sink(), add = TRUE)

cat("Official estimator event-study comparison\n")
cat("Panel:", panel_path, "\n")
cat("Started:", format(Sys.time()), "\n")

outcomes <- data.table(
  outcome = c(
    "eurod", "eurodcat", "casp", "loneliness",
    "sphus", "adl", "iadl", "formal_home_care",
    "any_formal_care", "nursing_home_12m"
  ),
  label = c(
    "EURO-D depression score", "Depression indicator (EURO-D >= 4)",
    "CASP quality of life", "Loneliness",
    "Self-rated health", "ADL limitations", "IADL limitations",
    "Formal home care", "Any formal care", "Nursing home in last 12 months"
  ),
  family = c(
    rep("Mental health and social well-being", 4),
    rep("Physical health and care use", 6)
  ),
  order = seq_len(10)
)

test_outcome <- Sys.getenv("TEST_OUTCOME", unset = "")
if (nzchar(test_outcome)) {
  if (!test_outcome %in% outcomes$outcome) stop("Unknown TEST_OUTCOME: ", test_outcome)
  outcomes <- outcomes[outcome == test_outcome]
  cat("Test mode, outcome:", test_outcome, "\n")
}

panel <- readRDS(panel_path)
setDT(panel)
panel[, analysis_sample := regular_main == TRUE & multiple_partner_ids == FALSE]
panel[, analysis_weight := fifelse(is.na(dw) | dw <= 0, 1, as.numeric(dw))]
panel[, age_sq := age_int^2]
panel[, country_wave := interaction(country, wave_order, drop = TRUE)]
panel[, g_year := as.numeric(fifelse(
  ever_spouse_death == TRUE & treated_prepost == TRUE & !is.na(spouse_death_year),
  as.integer(spouse_death_year),
  0L
))]

# Exclude observed deaths that lack a usable pre/post transition instead of coding them as never treated.
panel <- panel[
  analysis_sample == TRUE &
    (ever_spouse_death == FALSE | g_year > 0L) &
    !is.na(survey_year) & !is.na(age_int) & !is.na(country)
]

# At most one observation per person and calendar year is required by all three packages.
setorder(panel, mergeid, survey_year, wave_order)
panel <- panel[, .SD[1], by = .(mergeid, survey_year)]
panel[, id_num := .GRP, by = mergeid]
never_code <- max(panel$survey_year, na.rm = TRUE) + 100L
panel[, g_year_sa := fifelse(g_year == 0L, never_code, g_year)]

cat("Eligible rows:", nrow(panel), "persons:", uniqueN(panel$mergeid),
    "treated persons:", uniqueN(panel[g_year > 0L, mergeid]), "\n")

event_grid <- c(-4L, -3L, -2L, -1L, 0L, 1L, 2L, 3L, 4L)

prepare_outcome_data <- function(y) {
  work <- copy(panel[!is.na(get(y))])
  setnames(work, y, "y")

  support <- work[, .(
    n_obs = .N,
    n_pre = sum(g_year > 0L & survey_year < g_year),
    n_post = sum(g_year > 0L & survey_year >= g_year),
    treated = first(g_year) > 0L
  ), by = mergeid]
  valid_ids <- support[
    (treated == TRUE & n_pre >= 1L & n_post >= 1L) |
      (treated == FALSE & n_obs >= 2L),
    mergeid
  ]
  work <- work[mergeid %in% valid_ids]
  work[, id_num := .GRP, by = mergeid]
  # The official BJS R implementation is numerically unstable with SHARE's
  # highly dispersed cross-sectional weights. The common estimator comparison
  # is therefore unweighted; the paper's weighted estimates remain the benchmark.
  work[, estimator_weight := 1]
  work[]
}

add_reference <- function(tab, estimator, y, label, family, n_obs, n_ids, n_treated) {
  ref <- data.table(
    outcome = y,
    label = label,
    family = family,
    estimator = estimator,
    event_time = -1L,
    estimate = 0,
    std_error = 0,
    conf_low = 0,
    conf_high = 0,
    n_obs = n_obs,
    n_ids = n_ids,
    n_treated_ids = n_treated,
    status = "reference"
  )
  rbind(tab[event_time != -1L], ref, fill = TRUE)
}

run_bjs <- function(work, y, label, family) {
  cat("  BJS/didimputation\n")
  fit <- didimputation::did_imputation(
    data = as.data.frame(work),
    yname = "y",
    gname = "g_year",
    tname = "survey_year",
    idname = "mergeid",
    first_stage = ~ age_int + age_sq | mergeid + survey_year,
    wname = NULL,
    horizon = 0:4,
    pretrends = -4:-2,
    cluster_var = "mergeid"
  )
  tab <- as.data.table(fit)
  tab[, term_chr := as.character(term)]
  cat("    BJS terms:", paste(tab$term_chr, collapse = ", "), "\n")
  tab[, event_time := fcase(
    grepl("^-?[0-9]+$", term_chr), as.integer(term_chr),
    grepl("^tau[0-9]+$", term_chr), as.integer(sub("^tau", "", term_chr)),
    grepl("^pre[0-9]+$", term_chr), -as.integer(sub("^pre", "", term_chr)),
    default = NA_integer_
  )]
  tab <- tab[event_time %in% event_grid]
  setnames(tab, old = intersect(c("std.error", "conf.low", "conf.high"), names(tab)),
           new = intersect(c("std_error", "conf_low", "conf_high"),
                           c("std_error", "conf_low", "conf_high")[c("std.error", "conf.low", "conf.high") %in% names(tab)]))
  if (!"std_error" %in% names(tab)) tab[, std_error := NA_real_]
  if (!"conf_low" %in% names(tab)) tab[, conf_low := estimate - 1.96 * std_error]
  if (!"conf_high" %in% names(tab)) tab[, conf_high := estimate + 1.96 * std_error]
  out <- tab[, .(
    outcome = y, label = label, family = family,
    estimator = "BJS (didimputation)", event_time,
    estimate, std_error, conf_low, conf_high,
    n_obs = nrow(work), n_ids = uniqueN(work$mergeid),
    n_treated_ids = uniqueN(work[g_year > 0L, mergeid]), status = "estimated"
  )]
  add_reference(out, "BJS (didimputation)", y, label, family,
                nrow(work), uniqueN(work$mergeid), uniqueN(work[g_year > 0L, mergeid]))
}

run_sunab <- function(work, y, label, family) {
  cat("  Sun-Abraham/fixest::sunab\n")
  work <- copy(work[g_year == 0 | (survey_year - g_year) %in% event_grid])
  work[, rel_sa := fifelse(g_year > 0, survey_year - g_year, -1000)]
  fit <- fixest::feols(
    y ~ sunab(
      g_year_sa,
      rel_sa,
      ref.p = c(-1, .F),
      bin.c = "bin::2"
    ) + age_int + age_sq |
      mergeid + survey_year,
    data = work,
    weights = ~estimator_weight,
    cluster = ~mergeid
  )
  fit_dyn <- summary(fit, agg = "period")
  ct <- as.data.table(fit_dyn$coeftable, keep.rownames = "term")
  setnames(ct, c("Estimate", "Std. Error"), c("estimate", "std_error"), skip_absent = TRUE)
  ct[, event_time := suppressWarnings(as.integer(gsub(".*::", "", term)))]
  ct <- ct[event_time %in% event_grid]
  ct[, `:=`(
    conf_low = estimate - 1.96 * std_error,
    conf_high = estimate + 1.96 * std_error
  )]
  out <- ct[, .(
    outcome = y, label = label, family = family,
    estimator = "Sun-Abraham (fixest)", event_time,
    estimate, std_error, conf_low, conf_high,
    n_obs = nobs(fit), n_ids = uniqueN(work$mergeid),
    n_treated_ids = uniqueN(work[g_year > 0L, mergeid]), status = "estimated"
  )]
  add_reference(out, "Sun-Abraham (fixest)", y, label, family,
                nobs(fit), uniqueN(work$mergeid), uniqueN(work[g_year > 0L, mergeid]))
}

run_cs <- function(work, y, label, family) {
  cat("  Callaway-Sant'Anna/did\n")
  cs <- did::att_gt(
    yname = "y",
    tname = "survey_year",
    idname = "id_num",
    gname = "g_year",
    xformla = ~ age_int + age_sq,
    data = as.data.frame(work),
    panel = TRUE,
    allow_unbalanced_panel = TRUE,
    control_group = "notyettreated",
    base_period = "universal",
    est_method = "ipw",
    weightsname = NULL,
    bstrap = TRUE,
    biters = 199,
    cband = FALSE,
    clustervars = "id_num",
    print_details = FALSE
  )
  dyn <- did::aggte(
    cs,
    type = "dynamic",
    min_e = -4,
    max_e = 4,
    balance_e = NULL,
    bstrap = TRUE,
    biters = 199,
    cband = FALSE,
    na.rm = TRUE
  )
  out <- data.table(
    outcome = y, label = label, family = family,
    estimator = "Callaway-Sant'Anna (did)",
    event_time = as.integer(dyn$egt),
    estimate = as.numeric(dyn$att.egt),
    std_error = as.numeric(dyn$se.egt)
  )
  out <- out[event_time %in% event_grid]
  out[, `:=`(
    conf_low = estimate - 1.96 * std_error,
    conf_high = estimate + 1.96 * std_error,
    n_obs = nrow(work),
    n_ids = uniqueN(work$mergeid),
    n_treated_ids = uniqueN(work[g_year > 0L, mergeid]),
    status = "estimated"
  )]
  out[is.na(std_error) & is.finite(estimate) & abs(estimate) < 1e-12, `:=`(
    std_error = 0,
    conf_low = 0,
    conf_high = 0,
    status = "observed_reference"
  )]
  out[is.na(std_error), `:=`(
    estimate = NA_real_, conf_low = NA_real_, conf_high = NA_real_,
    status = "unsupported"
  )]
  out
}

all_results <- list()
diagnostics <- list()
errors <- list()

for (i in seq_len(nrow(outcomes))) {
  y <- outcomes$outcome[i]
  label <- outcomes$label[i]
  family <- outcomes$family[i]
  cat("\nOutcome:", y, "-", label, "\n")
  work <- prepare_outcome_data(y)
  n_obs <- nrow(work)
  n_ids <- uniqueN(work$mergeid)
  n_treated <- uniqueN(work[g_year > 0L, mergeid])
  cat("  Common input rows:", n_obs, "persons:", n_ids,
      "treated persons:", n_treated, "\n")
  diagnostics[[y]] <- data.table(
    outcome = y, label = label, family = family,
    n_obs = n_obs, n_ids = n_ids, n_treated_ids = n_treated,
    min_year = min(work$survey_year), max_year = max(work$survey_year)
  )

  runners <- list(
    "BJS (didimputation)" = run_bjs,
    "Sun-Abraham (fixest)" = run_sunab,
    "Callaway-Sant'Anna (did)" = run_cs
  )
  for (estimator_name in names(runners)) {
    result <- tryCatch(
      runners[[estimator_name]](work, y, label, family),
      error = function(e) {
        msg <- conditionMessage(e)
        cat("    FAILED:", msg, "\n")
        errors[[paste(y, estimator_name, sep = "__")]] <<- data.table(
          outcome = y, label = label, estimator = estimator_name, error = msg
        )
        data.table()
      }
    )
    all_results[[paste(y, estimator_name, sep = "__")]] <- result
  }
}

results <- rbindlist(all_results, fill = TRUE)
sample_diagnostics <- rbindlist(diagnostics, fill = TRUE)
error_table <- rbindlist(errors, fill = TRUE)

if (nrow(results) == 0L) stop("All estimators failed; inspect ", log_path)
results <- merge(results, outcomes[, .(outcome, outcome_order = order)], by = "outcome", all.x = TRUE)
results[event_time != -1L & (!is.finite(std_error) | std_error > 10), status := "unstable_inference"]
setorder(results, outcome_order, estimator, event_time)

fwrite(results, file.path(table_dir, "official_estimators_event_study.csv"), na = "")
fwrite(sample_diagnostics, file.path(table_dir, "official_estimators_sample_diagnostics.csv"), na = "")
error_path <- file.path(table_dir, "official_estimators_errors.csv")
if (nrow(error_table) > 0L) {
  fwrite(error_table, error_path, na = "")
} else if (file.exists(error_path)) {
  file.remove(error_path)
}

versions <- data.table(
  package = c("R", "didimputation", "fixest", "did", "data.table"),
  version = c(
    paste(R.version$major, R.version$minor, sep = "."),
    as.character(packageVersion("didimputation")),
    as.character(packageVersion("fixest")),
    as.character(packageVersion("did")),
    as.character(packageVersion("data.table"))
  )
)
fwrite(versions, file.path(table_dir, "official_estimators_package_versions.csv"))

if (nzchar(test_outcome)) {
  cat("Test run complete; skipping HTML.\n")
  print(results)
  quit(save = "no", status = if (nrow(error_table) == 0L) 0L else 2L)
}

estimators <- c(
  "BJS (didimputation)",
  "Sun-Abraham (fixest)",
  "Callaway-Sant'Anna (did)"
)
colors <- c("#176b4d", "#155e75", "#9b3b35")
names(colors) <- estimators
symbols <- c("circle", "square", "diamond")
names(symbols) <- estimators

chart_specs <- lapply(seq_len(nrow(outcomes)), function(i) {
  y <- outcomes$outcome[i]
  traces <- lapply(estimators, function(est) {
    d <- results[outcome == y & estimator == est][order(event_time)]
    if (nrow(d) == 0L) return(NULL)
    hover_text <- sprintf(
      paste0(
        "<b>%s</b><br>Tiempo: %d<br>Efecto: %.3f<br>",
        "EE: %s<br>IC 95%%: [%s, %s]<br>",
        "Personas tratadas: %s<br>Estado: %s"
      ),
      est, d$event_time, d$estimate,
      ifelse(is.finite(d$std_error), sprintf("%.3f", d$std_error), "sin soporte"),
      ifelse(is.finite(d$conf_low), sprintf("%.3f", d$conf_low), "NA"),
      ifelse(is.finite(d$conf_high), sprintf("%.3f", d$conf_high), "NA"),
      format(
        d$n_treated_ids,
        big.mark = ".",
        decimal.mark = ",",
        scientific = FALSE
      ),
      d$status
    )
    unstable <- d$status == "unstable_inference"
    list(
      x = d$event_time,
      y = d$estimate,
      name = est,
      legendgroup = est,
      estimator = est,
      type = "scatter",
      mode = "lines+markers",
      line = list(color = unname(colors[est]), width = 2),
      marker = list(
        color = unname(colors[est]), size = 7,
        symbol = ifelse(unstable, "x", unname(symbols[est]))
      ),
      error_y = list(
        type = "data",
        symmetric = FALSE,
        array = d$conf_high - d$estimate,
        arrayminus = d$estimate - d$conf_low,
        color = unname(colors[est]),
        thickness = 1,
        width = 3,
        visible = TRUE
      ),
      text = hover_text,
      hovertemplate = "%{text}<extra></extra>"
    )
  })
  traces <- Filter(Negate(is.null), traces)
  scale_data <- results[
    outcome == y & is.finite(conf_low) & is.finite(conf_high) &
      status != "unstable_inference"
  ]
  y_min <- min(c(0, scale_data$conf_low), na.rm = TRUE)
  y_max <- max(c(0, scale_data$conf_high), na.rm = TRUE)
  y_pad <- max((y_max - y_min) * 0.12, 0.02)
  list(
    id = paste0("chart-", y),
    outcome = y,
    label = outcomes$label[i],
    family = outcomes$family[i],
    traces = traces,
    layout = list(
      height = 430,
      margin = list(l = 68, r = 25, t = 20, b = 60),
      paper_bgcolor = "#ffffff",
      plot_bgcolor = "#ffffff",
      hovermode = "x unified",
      legend = list(orientation = "h", y = -0.22, x = 0, groupclick = "toggleitem"),
      xaxis = list(
        title = "Años respecto a la muerte del cónyuge",
        tickmode = "array", tickvals = event_grid,
        range = c(-4.35, 4.35), zeroline = FALSE,
        gridcolor = "#e2e6e9"
      ),
      yaxis = list(
        title = "Efecto", range = c(y_min - y_pad, y_max + y_pad),
        zeroline = TRUE, zerolinecolor = "#59636d", gridcolor = "#e2e6e9"
      ),
      shapes = list(list(
        type = "line", x0 = -0.5, x1 = -0.5, y0 = 0, y1 = 1,
        yref = "paper", line = list(color = "#858d95", width = 1, dash = "dot")
      ))
    )
  )
})

charts_json <- toJSON(chart_specs, auto_unbox = TRUE, na = "null", digits = 12)
diagnostics_json <- toJSON(sample_diagnostics, dataframe = "rows", auto_unbox = TRUE, na = "null")
errors_json <- toJSON(error_table, dataframe = "rows", auto_unbox = TRUE, na = "null")
versions_text <- paste(paste0(versions$package, " ", versions$version), collapse = "; ")

plotly_js_path <- file.path(
  system.file("htmlwidgets", "lib", "plotlyjs", package = "plotly"),
  "plotly-latest.min.js"
)
if (!file.exists(plotly_js_path)) stop("Could not locate local plotly.js")
plotly_js <- paste(readLines(plotly_js_path, warn = FALSE, encoding = "UTF-8"), collapse = "\n")

css <- "
:root{--ink:#20252b;--muted:#626b73;--line:#cbd2d8;--paper:#fff;--wash:#f3f5f6;--green:#176b4d;--blue:#155e75;--red:#9b3b35}
*{box-sizing:border-box}body{margin:0;background:var(--wash);color:var(--ink);font-family:Inter,Segoe UI,Arial,sans-serif;font-size:15px;line-height:1.5;letter-spacing:0}
main{width:min(1220px,calc(100% - 28px));margin:20px auto 48px;background:var(--paper);border:1px solid var(--line);padding:34px 40px 48px}
h1,h2,h3{letter-spacing:0;line-height:1.2}h1{font-family:Georgia,serif;font-size:2.15rem;margin:0 0 6px}h2{font-size:1.35rem;margin:2rem 0 .65rem;border-bottom:1px solid var(--line);padding-bottom:.35rem}h3{font-size:1.02rem;margin:0 0 .2rem}.subtitle,.small{color:var(--muted)}
.summary{border-left:5px solid var(--green);background:#eef6f2;padding:14px 17px;margin:18px 0}.toolbar{position:sticky;top:0;z-index:20;background:#fff;border:1px solid var(--line);padding:10px 12px;display:flex;gap:18px;align-items:center;flex-wrap:wrap}.toolbar strong{font-size:.9rem}.toggle{display:inline-flex;align-items:center;gap:6px;white-space:nowrap}.toggle input{accent-color:var(--blue);width:17px;height:17px}
.chart-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}.chart-card{border:1px solid var(--line);padding:13px 13px 6px;min-width:0}.chart{width:100%;height:430px}.family{font-size:.78rem;text-transform:uppercase;color:var(--muted);font-weight:700}.table-wrap{overflow-x:auto}table{width:100%;border-collapse:collapse;font-size:.88rem}th,td{border:1px solid var(--line);padding:8px 9px;text-align:left}th{background:#e9eef0}.method{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}.method>div{border-top:4px solid var(--line);padding:10px 12px;background:#f8f9f9}.method .bjs{border-color:var(--green)}.method .sa{border-color:var(--blue)}.method .cs{border-color:var(--red)}code{font-family:Consolas,monospace;font-size:.9em}
@media(max-width:850px){main{width:100%;margin:0;padding:22px 14px 38px;border:0}.chart-grid,.method{grid-template-columns:1fr}h1{font-size:1.7rem}.toolbar{top:0}.chart{height:400px}}
"

html <- paste0(
  "<!DOCTYPE html><html lang=\"es\"><head><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width,initial-scale=1\"><title>Comparación oficial de estimadores de viudedad</title><style>",
  css, "</style><script>", plotly_js, "</script></head><body><main>",
  "<h1>Event studies con estimadores oficiales</h1>",
  "<p class=\"subtitle\">Replicación de las dos figuras principales del paper de <code>viudedad</code>. BJS, Sun-Abraham y Callaway-Sant'Anna sobre un panel de entrada armonizado y una ventana [-4,+4].</p>",
  "<div class=\"summary\"><strong>Cómo leerlo.</strong> Las tres líneas se estiman con sus paquetes oficiales y métodos nativos. BJS y Sun-Abraham usan <code>t=-1</code> como referencia. En Callaway-Sant'Anna, la última entrevista observada antes del tratamiento es la base efectiva y, con las olas bienales, suele corresponder a <code>t=-2</code>. Pulsa una línea en la leyenda o usa los controles globales para ocultar estimadores. Los intervalos son puntuales al 95%. Una cruz indica una celda cuya inferencia es numéricamente inestable y su intervalo queda recortado para no inutilizar la escala.</div>",
  "<div class=\"toolbar\"><strong>Estimadores visibles</strong>",
  "<label class=\"toggle\"><input type=\"checkbox\" data-estimator=\"BJS (didimputation)\" checked>BJS</label>",
  "<label class=\"toggle\"><input type=\"checkbox\" data-estimator=\"Sun-Abraham (fixest)\" checked>Sun-Abraham</label>",
  "<label class=\"toggle\"><input type=\"checkbox\" data-estimator=\"Callaway-Sant'Anna (did)\" checked>Callaway-Sant'Anna</label></div>",
  "<h2>Salud mental y bienestar social</h2><div id=\"mental-grid\" class=\"chart-grid\"></div>",
  "<h2>Salud física y uso de cuidados</h2><div id=\"care-grid\" class=\"chart-grid\"></div>",
  "<h2>Qué se ha armonizado</h2><div class=\"method\">",
  "<div class=\"bjs\"><h3>BJS</h3><p><code>didimputation::did_imputation</code>. Primera etapa con edad, edad al cuadrado y efectos fijos de persona y año; errores agrupados por persona.</p></div>",
  "<div class=\"sa\"><h3>Sun-Abraham</h3><p><code>fixest::sunab</code>. Cohorte definida por año de muerte, tiempo relativo observado, referencia -1, los mismos controles y efectos fijos, y agrupación por persona.</p></div>",
  "<div class=\"cs\"><h3>Callaway-Sant'Anna</h3><p><code>did::att_gt</code> y <code>aggte</code>, controles todavía no tratados, base universal definida por la última ola pretratamiento, IPW, edad y edad al cuadrado, y bootstrap agrupado por persona.</p></div></div>",
  "<p class=\"small\">La entrada se restringe, para cada outcome, a tratados con al menos una observación con outcome antes y después de la muerte y nunca tratados con al menos dos observaciones. Esta comparación es deliberadamente no ponderada: la implementación oficial de BJS produce una matriz de influencia inestable con los pesos transversales altamente dispersos de SHARE. Los resultados ponderados del paper siguen siendo el benchmark principal. Los paquetes no estiman exactamente el mismo estimando: la comparación evalúa dirección, timing y sensibilidad, no igualdad mecánica de coeficientes.</p>",
  "<h2>Soporte de la muestra</h2><div class=\"table-wrap\"><table id=\"support-table\"><thead><tr><th>Outcome</th><th>Observaciones</th><th>Personas</th><th>Tratadas</th><th>Años</th></tr></thead><tbody></tbody></table></div>",
  "<h2>Incidencias</h2><div id=\"errors\" class=\"small\"></div>",
  "<p class=\"small\"><strong>Software:</strong> ", versions_text, ". Generado el ", format(Sys.time(), "%d/%m/%Y %H:%M"), ". Tabla completa: <a href=\"../../outputs/tables/share/official_estimators_event_study.csv\">CSV de coeficientes</a>.</p>",
  "<script>const charts=", charts_json, ";const support=", diagnostics_json, ";const errors=", errors_json, ";",
  "const config={responsive:true,displaylogo:false,modeBarButtonsToRemove:['lasso2d','select2d']};",
  "charts.forEach(c=>{const grid=c.family.startsWith('Mental')?document.getElementById('mental-grid'):document.getElementById('care-grid');const card=document.createElement('section');card.className='chart-card';card.innerHTML='<div class=family>'+c.family+'</div><h3>'+c.label+'</h3><div class=chart id='+c.id+'></div>';grid.appendChild(card);Plotly.newPlot(c.id,c.traces,c.layout,config);});",
  "document.querySelectorAll('[data-estimator]').forEach(box=>box.addEventListener('change',()=>{charts.forEach(c=>{const idx=c.traces.map((t,i)=>t.estimator===box.dataset.estimator?i:-1).filter(i=>i>=0);if(idx.length)Plotly.restyle(c.id,{visible:box.checked?true:'legendonly'},idx);});}));",
  "const tb=document.querySelector('#support-table tbody');support.forEach(d=>{const tr=document.createElement('tr');tr.innerHTML='<td>'+d.label+'</td><td>'+Number(d.n_obs).toLocaleString('es-ES')+'</td><td>'+Number(d.n_ids).toLocaleString('es-ES')+'</td><td>'+Number(d.n_treated_ids).toLocaleString('es-ES')+'</td><td>'+d.min_year+'-'+d.max_year+'</td>';tb.appendChild(tr);});",
  "document.getElementById('errors').innerHTML=errors.length?'<ul>'+errors.map(e=>'<li><strong>'+e.label+' / '+e.estimator+':</strong> '+e.error+'</li>').join('')+'</ul>':'Todos los modelos finalizaron sin errores.';",
  "</script></main></body></html>"
)

writeLines(enc2utf8(html), html_path, useBytes = TRUE)
cat("\nSaved HTML:", html_path, "\n")
cat("Saved estimates:", file.path(table_dir, "official_estimators_event_study.csv"), "\n")
cat("Completed:", format(Sys.time()), "\n")
