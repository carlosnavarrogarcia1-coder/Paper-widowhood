library(contdid)
library(readr)
library(dplyr)

df <- read_csv("Nueva carpeta/output/contdid_spain_panel.csv", show_col_types = FALSE)

# Main dose-response models
outcomes <- c("retired", "eurod", "adl", "iadl", "sphus", "casp", "loneliness")
results <- list()

for (y in outcomes) {
  message("Estimating ", y)
  cd <- cont_did(
    yname = y,
    dname = "D",
    gname = "G",
    tname = "time",
    idname = "id",
    data = df,
    target_parameter = "slope",
    aggregation = "dose",
    treatment_type = "continuous",
    dose_est_method = "parametric",
    degree = 3,
    num_knots = 1,
    allow_unbalanced_panel = TRUE,
    control_group = "notyettreated",
    anticipation = 0,
    weightsname = "dw",
    alp = 0.05,
    bstrap = TRUE,
    cband = TRUE,
    biters = 999,
    clustervars = c("id"),
    base_period = "universal",
    print_details = TRUE
  )
  results[[y]] <- cd
  saveRDS(cd, file = paste0("Nueva carpeta/output/contdid_", y, "_spain.rds"))
}

# Optional event-study version for EURO-D
cd_event_eurod <- cont_did(
  yname = "eurod",
  dname = "D",
  gname = "G",
  tname = "time",
  idname = "id",
  data = df,
  target_parameter = "level",
  aggregation = "eventstudy",
  treatment_type = "continuous",
  dose_est_method = "parametric",
  degree = 3,
  num_knots = 1,
  allow_unbalanced_panel = TRUE,
  control_group = "notyettreated",
  anticipation = 0,
  weightsname = "dw",
  alp = 0.05,
  bstrap = TRUE,
  cband = TRUE,
  biters = 999,
  clustervars = c("id"),
  base_period = "universal",
  print_details = TRUE
)

saveRDS(cd_event_eurod, file = "Nueva carpeta/output/contdid_eurod_eventstudy_spain.rds")
print(summary(cd_event_eurod))
