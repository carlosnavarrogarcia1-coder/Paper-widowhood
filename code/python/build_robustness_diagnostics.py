from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

try:
    import statsmodels.api as sm
except ImportError:  # pragma: no cover
    sm = None


ROOT = Path(__file__).resolve().parent
DATA = ROOT / "viudedad DiD"
PANEL = DATA / "widowhood_panel_partner_predeath_health.csv"
OUT_TABLES = DATA / "a. salidas_paper" / "tables"
OUT_FIGS = DATA / "a. salidas_paper" / "figures"
OUT_TABLES.mkdir(parents=True, exist_ok=True)
OUT_FIGS.mkdir(parents=True, exist_ok=True)

OUTCOMES = {
    "eurod": "EURO-D",
    "log_equiv_household_income": "Log equiv. income",
    "adl": "ADL",
    "iadl": "IADL",
    "casp": "CASP-12",
}

BASE_COVARS = [
    "partner_predeath_health_score",
    "eurod",
    "adl",
    "iadl",
    "casp",
    "log_equiv_household_income",
]


def load_panel() -> pd.DataFrame:
    df = pd.read_csv(PANEL)
    df = df[df["event_time_years"].between(-5, 5)].copy()
    df["event_time_years"] = df["event_time_years"].astype(int)
    for c in OUTCOMES:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce")
    return df


def pairwise_balanced_changes(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for outcome, label in OUTCOMES.items():
        wide = df.pivot_table(index="mergeid", columns="event_time_years", values=outcome, aggfunc="first")
        if -1 not in wide.columns:
            continue
        for t in [0, 1, 2, 3]:
            if t not in wide.columns:
                continue
            sub = wide[[-1, t]].dropna()
            change = sub[t] - sub[-1]
            rows.append(
                {
                    "outcome": outcome,
                    "label": label,
                    "event_time": t,
                    "n_persons": int(change.shape[0]),
                    "baseline_mean_t_minus_1": float(sub[-1].mean()),
                    "post_mean": float(sub[t].mean()),
                    "mean_change": float(change.mean()),
                    "se_change": float(change.std(ddof=1) / np.sqrt(change.shape[0])) if change.shape[0] > 1 else np.nan,
                }
            )
    res = pd.DataFrame(rows)
    res["ci_low"] = res["mean_change"] - 1.96 * res["se_change"]
    res["ci_high"] = res["mean_change"] + 1.96 * res["se_change"]
    return res


def strict_balanced_short(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for outcome, label in OUTCOMES.items():
        wide = df.pivot_table(index="mergeid", columns="event_time_years", values=outcome, aggfunc="first")
        needed = [-1, 0, 1]
        if not set(needed).issubset(wide.columns):
            continue
        sub = wide[needed].dropna()
        for t in [0, 1]:
            change = sub[t] - sub[-1]
            rows.append(
                {
                    "outcome": outcome,
                    "label": label,
                    "event_time": t,
                    "n_persons": int(change.shape[0]),
                    "baseline_mean_t_minus_1": float(sub[-1].mean()),
                    "post_mean": float(sub[t].mean()),
                    "mean_change": float(change.mean()),
                    "se_change": float(change.std(ddof=1) / np.sqrt(change.shape[0])) if change.shape[0] > 1 else np.nan,
                }
            )
    res = pd.DataFrame(rows)
    res["ci_low"] = res["mean_change"] - 1.96 * res["se_change"]
    res["ci_high"] = res["mean_change"] + 1.96 * res["se_change"]
    return res


def attrition_selection(df: pd.DataFrame) -> pd.DataFrame:
    baseline = df[df["event_time_years"].eq(-1)].drop_duplicates("mergeid").set_index("mergeid")
    post = df[df["event_time_years"].eq(1)].drop_duplicates("mergeid").set_index("mergeid")
    base = baseline.copy()
    post_any = post[["eurod", "casp", "adl", "iadl", "log_equiv_household_income"]].notna().any(axis=1)
    base["observed_any_t1"] = post_any.reindex(base.index).fillna(False).astype(bool)
    base["observed_eurod_t1"] = post["eurod"].notna().reindex(base.index).fillna(False).astype(bool)
    covars = [c for c in BASE_COVARS if c in base.columns]
    rows = []
    for flag in ["observed_any_t1", "observed_eurod_t1"]:
        for c in covars:
            obs = base.loc[base[flag], c].dropna()
            miss = base.loc[~base[flag], c].dropna()
            rows.append(
                {
                    "observation_flag": flag,
                    "baseline_variable": c,
                    "n_observed": int(obs.shape[0]),
                    "mean_observed": float(obs.mean()) if obs.shape[0] else np.nan,
                    "n_not_observed": int(miss.shape[0]),
                    "mean_not_observed": float(miss.mean()) if miss.shape[0] else np.nan,
                    "difference_observed_minus_not": float(obs.mean() - miss.mean()) if obs.shape[0] and miss.shape[0] else np.nan,
                }
            )
    return pd.DataFrame(rows)


def _fit_observation_weights(base: pd.DataFrame, observed: pd.Series) -> pd.Series:
    if sm is None:
        return pd.Series(1.0, index=base.index)
    covars = [c for c in BASE_COVARS if c in base.columns]
    x = base[covars].copy()
    x = x.apply(pd.to_numeric, errors="coerce")
    for c in x.columns:
        x[c] = x[c].fillna(x[c].median())
        sd = x[c].std()
        if np.isfinite(sd) and sd > 0:
            x[c] = (x[c] - x[c].mean()) / sd
    if "partner_death_anticipability_group" in base.columns:
        dummies = pd.get_dummies(base["partner_death_anticipability_group"], prefix="partner", dummy_na=True)
        x = pd.concat([x, dummies], axis=1)
    x = sm.add_constant(x, has_constant="add").astype(float)
    y = observed.astype(int).reindex(x.index).fillna(0)
    try:
        model = sm.Logit(y, x).fit_regularized(disp=False, maxiter=200, alpha=1.0)
        p = pd.Series(model.predict(x), index=x.index)
    except Exception:
        p = pd.Series(float(y.mean()), index=x.index)
    p = p.clip(0.05, 0.98)
    return 1.0 / p


def ipcw_changes(df: pd.DataFrame) -> pd.DataFrame:
    baseline = df[df["event_time_years"].eq(-1)].drop_duplicates("mergeid").set_index("mergeid")
    rows = []
    for outcome, label in OUTCOMES.items():
        base_y = baseline[outcome].dropna()
        for t in [0, 1]:
            post = df[df["event_time_years"].eq(t)].drop_duplicates("mergeid").set_index("mergeid")
            eligible = baseline.loc[baseline.index.intersection(base_y.index)].copy()
            observed = post[outcome].notna().reindex(eligible.index).fillna(False)
            weights = _fit_observation_weights(eligible, observed)
            ids = eligible.index[observed]
            if len(ids) == 0:
                continue
            change = post.loc[ids, outcome] - baseline.loc[ids, outcome]
            unweighted = float(change.mean())
            w = weights.loc[ids]
            weighted = float((change * w).sum() / w.sum())
            rows.append(
                {
                    "outcome": outcome,
                    "label": label,
                    "event_time": t,
                    "n_observed_pairs": int(len(ids)),
                    "unweighted_change": unweighted,
                    "ipcw_change": weighted,
                    "difference_ipcw_minus_unweighted": weighted - unweighted,
                    "mean_weight": float(w.mean()),
                    "max_weight": float(w.max()),
                }
            )
    return pd.DataFrame(rows)


def plot_changes(df: pd.DataFrame, value: str, filename: str, title: str) -> None:
    plot_df = df[df["event_time"].isin([0, 1])].copy()
    outcomes = [o for o in OUTCOMES if o in set(plot_df["outcome"])]
    fig, axes = plt.subplots(1, len(outcomes), figsize=(3.2 * len(outcomes), 3.4), sharex=False)
    if len(outcomes) == 1:
        axes = [axes]
    for ax, outcome in zip(axes, outcomes):
        sub = plot_df[plot_df["outcome"].eq(outcome)].sort_values("event_time")
        ax.bar(sub["event_time"].astype(str), sub[value], color=["#2B6CB0", "#C05621"], width=0.62)
        ax.axhline(0, color="#333333", lw=0.8)
        ax.set_title(OUTCOMES[outcome], fontsize=10, weight="bold")
        ax.set_xlabel("Event time")
        ax.grid(axis="y", color="#E6E8EB", lw=0.8)
        for spine in ["top", "right"]:
            ax.spines[spine].set_visible(False)
    axes[0].set_ylabel("Change from t=-1")
    fig.suptitle(title, fontsize=13, weight="bold", y=1.04)
    fig.tight_layout()
    for ext in ["svg", "png"]:
        fig.savefig(OUT_FIGS / f"{filename}.{ext}", dpi=220, bbox_inches="tight")
    plt.close(fig)


def plot_ipcw(df: pd.DataFrame) -> None:
    plot_df = df[df["event_time"].eq(1)].copy()
    outcomes = [o for o in OUTCOMES if o in set(plot_df["outcome"])]
    x = np.arange(len(outcomes))
    width = 0.36
    fig, ax = plt.subplots(figsize=(8.8, 4.2))
    vals_unw = [plot_df.loc[plot_df["outcome"].eq(o), "unweighted_change"].iloc[0] for o in outcomes]
    vals_w = [plot_df.loc[plot_df["outcome"].eq(o), "ipcw_change"].iloc[0] for o in outcomes]
    ax.bar(x - width / 2, vals_unw, width=width, label="Unweighted", color="#718096")
    ax.bar(x + width / 2, vals_w, width=width, label="IPCW", color="#2B6CB0")
    ax.axhline(0, color="#333333", lw=0.8)
    ax.set_xticks(x)
    ax.set_xticklabels([OUTCOMES[o] for o in outcomes], rotation=20, ha="right")
    ax.set_ylabel("Change from t=-1 to t=+1")
    ax.set_title("Sensitivity to inverse-probability observation weights", weight="bold")
    ax.grid(axis="y", color="#E6E8EB", lw=0.8)
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    ax.legend(frameon=False)
    fig.tight_layout()
    for ext in ["svg", "png"]:
        fig.savefig(OUT_FIGS / f"figure_robustness_ipcw_changes_t1.{ext}", dpi=220, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    df = load_panel()
    pairwise = pairwise_balanced_changes(df)
    strict = strict_balanced_short(df)
    selection = attrition_selection(df)
    ipcw = ipcw_changes(df)

    pairwise.to_csv(OUT_TABLES / "widowhood_robustness_pairwise_balanced_changes.csv", index=False)
    strict.to_csv(OUT_TABLES / "widowhood_robustness_strict_balanced_short_changes.csv", index=False)
    selection.to_csv(OUT_TABLES / "widowhood_robustness_attrition_selection_t1.csv", index=False)
    ipcw.to_csv(OUT_TABLES / "widowhood_robustness_ipcw_changes.csv", index=False)

    plot_changes(pairwise, "mean_change", "figure_robustness_pairwise_balanced_changes", "Pairwise-balanced changes")
    plot_changes(strict, "mean_change", "figure_robustness_strict_balanced_short_changes", "Strict-balanced short-window changes")
    plot_ipcw(ipcw)

    print("Pairwise-balanced changes")
    print(pairwise[pairwise["event_time"].isin([0, 1])].to_string(index=False))
    print("\nStrict-balanced short-window changes")
    print(strict.to_string(index=False))
    print("\nAttrition selection at t=+1")
    print(selection.to_string(index=False))
    print("\nIPCW changes")
    print(ipcw.to_string(index=False))
    print(f"\nWrote robustness diagnostics to {OUT_TABLES} and {OUT_FIGS}")


if __name__ == "__main__":
    main()
