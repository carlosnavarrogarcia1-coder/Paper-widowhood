from pathlib import Path

import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parent
OUT = ROOT / "presentation_outputs" / "ppt_assets"
OUT.mkdir(parents=True, exist_ok=True)


def save_math(name: str, math: str, figsize, fontsize: int) -> None:
    fig = plt.figure(figsize=figsize, dpi=240)
    fig.patch.set_alpha(0)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.axis("off")
    ax.text(0.5, 0.5, math, ha="center", va="center", fontsize=fontsize, color="#0B1F3A")
    fig.savefig(OUT / name, dpi=240, transparent=True, bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)


save_math(
    "model_formula_transparent.png",
    (
        r"$Y_{it}=\sum_{k\neq -1}\beta_k\,\mathbf{1}\{event\_time_{it}=k\}"
        r"+\alpha_i+\lambda_t+f(age_{it})+\varepsilon_{it}$"
    ),
    (11.2, 1.0),
    28,
)

params = {
    "param_beta_k.png": r"$\beta_k$",
    "param_alpha_i.png": r"$\alpha_i$",
    "param_lambda_t.png": r"$\lambda_t$",
    "param_f_age.png": r"$f(age_{it})$",
    "param_eps_it.png": r"$\varepsilon_{it}$",
}

for filename, expr in params.items():
    save_math(filename, expr, (1.45, 0.45), 25)

print(OUT)
