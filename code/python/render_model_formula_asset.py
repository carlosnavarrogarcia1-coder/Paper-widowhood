from pathlib import Path

import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parent
OUT = ROOT / "presentation_outputs" / "ppt_assets"
OUT.mkdir(parents=True, exist_ok=True)
PNG = OUT / "event_study_formula_latex.png"

formula = (
    r"$Y_{it} = \sum_{k \ne -1} \beta_k \mathbf{1}\{event\_time_{it}=k\}"
    r" + \alpha_i + \lambda_t + f(age_{it}) + \varepsilon_{it}$"
)

fig = plt.figure(figsize=(13.2, 1.15), dpi=220)
fig.patch.set_facecolor("white")
ax = fig.add_axes([0, 0, 1, 1])
ax.axis("off")
ax.text(
    0.5,
    0.5,
    formula,
    ha="center",
    va="center",
    fontsize=25,
    color="#0B1F3A",
)
fig.savefig(PNG, dpi=220, facecolor="white", bbox_inches="tight", pad_inches=0.18)
plt.close(fig)
print(PNG)
