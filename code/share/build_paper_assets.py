from __future__ import annotations

import html
import re
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DOCS = PROJECT_ROOT / "docs"
OUT = PROJECT_ROOT / "Nueva carpeta" / "output"
FIGS = DOCS / "figures"
SOURCE_MD = DOCS / "manuscript_retirement_eligibility_mental_health_draft.md"
LATEX_OUT = DOCS / "manuscript_retirement_eligibility_mental_health_draft.tex"
HTML_OUT = DOCS / "manuscript_retirement_eligibility_mental_health_latex_style.html"
REVISED_MD = DOCS / "manuscript_retirement_eligibility_mental_health_revised.md"
REVISED_LATEX_OUT = DOCS / "manuscript_retirement_eligibility_mental_health_revised.tex"
REVISED_HTML_OUT = DOCS / "manuscript_retirement_eligibility_mental_health_revised_latex_style.html"
COMPACT_MD = DOCS / "manuscript_retirement_eligibility_mental_health_compact.md"
COMPACT_LATEX_OUT = DOCS / "manuscript_retirement_eligibility_mental_health_compact.tex"
COMPACT_HTML_OUT = DOCS / "manuscript_retirement_eligibility_mental_health_compact_latex_style.html"


EVENT_ORDER = ["[-48,-37]", "[-36,-25]", "[-24,-13]", "[-6,-1]", "0", "[1,6]", "[7,12]", "[13,24]", "[25,36]"]
EVENT_X = {
    "[-48,-37]": -42.5,
    "[-36,-25]": -30.5,
    "[-24,-13]": -18.5,
    "[-6,-1]": -3.5,
    "0": 0,
    "[1,6]": 3.5,
    "[7,12]": 9.5,
    "[13,24]": 18.5,
    "[25,36]": 30.5,
}
EVENT_LABELS = {
    "[-48,-37]": "-48 to -37",
    "[-36,-25]": "-36 to -25",
    "[-24,-13]": "-24 to -13",
    "[-6,-1]": "-6 to -1",
    "0": "0",
    "[1,6]": "1 to 6",
    "[7,12]": "7 to 12",
    "[13,24]": "13 to 24",
    "[25,36]": "25 to 36",
}

PRETREND_ORDER = ["[-36,-25]", "[-24,-13]", "[-12,-7]", "[-6,-1]", "0", "[1,6]", "[7,12]", "[13,24]"]
PRETREND_X = {
    "[-36,-25]": -30.5,
    "[-24,-13]": -18.5,
    "[-12,-7]": -9.5,
    "[-6,-1]": -3.5,
    "0": 0,
    "[1,6]": 3.5,
    "[7,12]": 9.5,
    "[13,24]": 18.5,
}
PRETREND_LABELS = {
    "[-36,-25]": "-36 to -25",
    "[-24,-13]": "-24 to -13",
    "[-12,-7]": "-12 to -7",
    "[-6,-1]": "-6 to -1",
    "0": "0",
    "[1,6]": "1 to 6",
    "[7,12]": "7 to 12",
    "[13,24]": "13 to 24",
}

FIGURE_FONT = "Georgia, 'Times New Roman', serif"
TEXT_COLOR = "#1f2933"
MUTED = "#5b6570"
AXIS = "#31424f"
GRID = "#d9e0e8"
ZERO = "#7e8a96"
BLUE = "#1f6f8b"
BLUE_LIGHT = "#8ab6c9"
ORANGE = "#b8552a"
ORANGE_LIGHT = "#d7a38a"
PAPER = "#ffffff"
PANEL = "#f7f9fb"


def svg_style(extra: str) -> str:
    return (
        "<style>"
        f"text{{font-family:{FIGURE_FONT};fill:{TEXT_COLOR}}}"
        f".title{{font-size:24px;font-weight:700}}"
        f".subtitle{{font-size:14px;fill:{MUTED}}}"
        f".axis{{stroke:{AXIS};stroke-width:1.2;shape-rendering:crispEdges}}"
        f".grid{{stroke:{GRID};stroke-width:1;shape-rendering:crispEdges}}"
        f".zero{{stroke:{ZERO};stroke-width:1.4;shape-rendering:crispEdges}}"
        f".label{{font-size:13px}}"
        f".tick{{font-size:12px;fill:{MUTED}}}"
        f".legend{{font-size:13px;fill:{MUTED}}}"
        f".note{{font-size:12px;fill:{MUTED}}}"
        f".line{{fill:none;stroke:{BLUE};stroke-width:2.6;stroke-linecap:round;stroke-linejoin:round}}"
        f".ci{{stroke:{BLUE_LIGHT};stroke-width:2.2;stroke-linecap:round}}"
        f".dot{{fill:{PAPER};stroke:{BLUE};stroke-width:2}}"
        f".bar{{fill:{BLUE};opacity:.92}}"
        f".main{{fill:{BLUE};stroke:{TEXT_COLOR};stroke-width:1.1}}"
        f".placebo{{fill:{ORANGE};stroke:{TEXT_COLOR};stroke-width:1.1}}"
        f".band{{fill:{PANEL};stroke:none}}"
        f".section{{font-size:13px;font-weight:700;fill:{TEXT_COLOR}}}"
        f"{extra}"
        "</style>"
    )


def scale(value: float, src_min: float, src_max: float, dst_min: float, dst_max: float) -> float:
    if src_max == src_min:
        return (dst_min + dst_max) / 2
    return dst_min + (value - src_min) * (dst_max - dst_min) / (src_max - src_min)


def svg_line_plot(
    rows: pd.DataFrame,
    title: str,
    subtitle: str,
    y_label: str,
    target: Path,
    y_min: float | None = None,
    y_max: float | None = None,
) -> None:
    width, height = 900, 540
    left, right, top, bottom = 98, 40, 80, 86
    plot_w, plot_h = width - left - right, height - top - bottom
    xs = [EVENT_X[b] for b in EVENT_ORDER]
    coefs = [float(rows.loc[rows["event_bin"].eq(b), "coef"].iloc[0]) for b in EVENT_ORDER]
    ses = [float(rows.loc[rows["event_bin"].eq(b), "se_cluster_person"].iloc[0]) for b in EVENT_ORDER]
    lows = [c - 1.96 * se for c, se in zip(coefs, ses)]
    highs = [c + 1.96 * se for c, se in zip(coefs, ses)]
    ymin = min(lows + [0.0]) if y_min is None else y_min
    ymax = max(highs + [0.0]) if y_max is None else y_max
    pad = (ymax - ymin) * 0.12 if ymax > ymin else 1
    ymin -= pad
    ymax += pad

    def sx(x: float) -> float:
        return scale(x, min(xs), max(xs), left, left + plot_w)

    def sy(y: float) -> float:
        return scale(y, ymin, ymax, top + plot_h, top)

    zero_y = sy(0)
    points = " ".join(f"{sx(x):.1f},{sy(y):.1f}" for x, y in zip(xs, coefs))
    elements: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        svg_style(""),
        f'<rect x="0" y="0" width="{width}" height="{height}" fill="{PAPER}"/>',
        f'<rect x="{left}" y="{top}" width="{plot_w}" height="{plot_h}" rx="2" fill="{PANEL}"/>',
        f'<text class="title" x="{left}" y="34">{html.escape(title)}</text>',
        f'<text class="subtitle" x="{left}" y="58">{html.escape(subtitle)}</text>',
        f'<line class="axis" x1="{left}" y1="{top + plot_h}" x2="{left + plot_w}" y2="{top + plot_h}"/>',
        f'<line class="axis" x1="{left}" y1="{top}" x2="{left}" y2="{top + plot_h}"/>',
        f'<line class="zero" x1="{left}" y1="{zero_y:.1f}" x2="{left + plot_w}" y2="{zero_y:.1f}"/>',
    ]

    for frac in [0, 0.25, 0.5, 0.75, 1]:
        val = ymax - frac * (ymax - ymin)
        y = sy(val)
        elements.append(f'<line class="grid" x1="{left}" y1="{y:.1f}" x2="{left + plot_w}" y2="{y:.1f}"/>')
        elements.append(f'<text class="tick" x="{left - 10}" y="{y + 4:.1f}" text-anchor="end">{val:.2f}</text>')

    for x, coef, lo, hi, bin_label in zip(xs, coefs, lows, highs, EVENT_ORDER):
        px = sx(x)
        elements.append(f'<line class="ci" x1="{px:.1f}" y1="{sy(lo):.1f}" x2="{px:.1f}" y2="{sy(hi):.1f}"/>')
        elements.append(f'<line class="ci" x1="{px - 6:.1f}" y1="{sy(lo):.1f}" x2="{px + 6:.1f}" y2="{sy(lo):.1f}"/>')
        elements.append(f'<line class="ci" x1="{px - 6:.1f}" y1="{sy(hi):.1f}" x2="{px + 6:.1f}" y2="{sy(hi):.1f}"/>')
        elements.append(f'<text class="tick" x="{px:.1f}" y="{top + plot_h + 24}" text-anchor="middle">{EVENT_LABELS[bin_label]}</text>')

    elements.append(f'<polyline class="line" points="{points}"/>')
    for x, coef in zip(xs, coefs):
        elements.append(f'<circle class="dot" cx="{sx(x):.1f}" cy="{sy(coef):.1f}" r="5"/>')

    ref_x = scale(0, min(xs), max(xs), left, left + plot_w)
    elements.append(f'<line x1="{ref_x:.1f}" y1="{top}" x2="{ref_x:.1f}" y2="{top + plot_h}" stroke="{ZERO}" stroke-width="1.2" stroke-dasharray="5 5"/>')
    elements.append(f'<text class="label" x="{left + plot_w / 2}" y="{height - 24}" text-anchor="middle">Months from legal retirement eligibility</text>')
    elements.append(f'<text class="label" transform="translate(24 {top + plot_h / 2}) rotate(-90)" text-anchor="middle">{html.escape(y_label)}</text>')
    elements.append("</svg>")
    target.write_text("\n".join(elements), encoding="utf-8")


def svg_window_mean_plot(
    df: pd.DataFrame,
    outcome: str,
    target: Path,
    title: str,
    subtitle: str,
    y_label: str,
) -> None:
    window_defs = [
        ("[-36,-25]", -36, -25),
        ("[-24,-13]", -24, -13),
        ("[-12,-7]", -12, -7),
        ("[-6,-1]", -6, -1),
        ("0", 0, 0),
        ("[1,6]", 1, 6),
        ("[7,12]", 7, 12),
        ("[13,24]", 13, 24),
    ]
    rows = []
    for label, lo, hi in window_defs:
        if label == "0":
            sub = df.loc[df["months_to_eligibility"].eq(0) & df[outcome].notna()].copy()
        else:
            sub = df.loc[
                df["months_to_eligibility"].between(lo, hi, inclusive="both") & df[outcome].notna()
            ].copy()
        if sub.empty:
            continue
        mean = float(sub[outcome].mean())
        sd = float(sub[outcome].std(ddof=1))
        n = int(sub[outcome].count())
        se = sd / (n ** 0.5) if n > 1 else 0.0
        rows.append({"event_bin": label, "mean": mean, "se": se, "n": n})
    if not rows:
        return

    agg = pd.DataFrame(rows)
    xs = [PRETREND_X[b] for b in agg["event_bin"].tolist()]
    means = agg["mean"].astype(float).tolist()
    ses = agg["se"].astype(float).tolist()
    lows = [m - 1.96 * se for m, se in zip(means, ses)]
    highs = [m + 1.96 * se for m, se in zip(means, ses)]

    width, height = 900, 540
    left, right, top, bottom = 98, 40, 80, 86
    plot_w, plot_h = width - left - right, height - top - bottom
    ymin = min(lows)
    ymax = max(highs)
    pad = (ymax - ymin) * 0.12 if ymax > ymin else 1
    ymin -= pad
    ymax += pad

    def sx(x: float) -> float:
        return scale(x, min(xs), max(xs), left, left + plot_w)

    def sy(y: float) -> float:
        return scale(y, ymin, ymax, top + plot_h, top)

    zero_x = sx(0)
    points = " ".join(f"{sx(x):.1f},{sy(y):.1f}" for x, y in zip(xs, means))
    elements: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        svg_style(""),
        f'<rect x="0" y="0" width="{width}" height="{height}" fill="{PAPER}"/>',
        f'<rect x="{left}" y="{top}" width="{plot_w}" height="{plot_h}" rx="2" fill="{PANEL}"/>',
        f'<text class="title" x="{left}" y="34">{html.escape(title)}</text>',
        f'<text class="subtitle" x="{left}" y="58">{html.escape(subtitle)}</text>',
        f'<line class="axis" x1="{left}" y1="{top + plot_h}" x2="{left + plot_w}" y2="{top + plot_h}"/>',
        f'<line class="axis" x1="{left}" y1="{top}" x2="{left}" y2="{top + plot_h}"/>',
        f'<line class="zero" x1="{zero_x:.1f}" y1="{top}" x2="{zero_x:.1f}" y2="{top + plot_h}" stroke-dasharray="5 5"/>',
    ]

    for frac in [0, 0.25, 0.5, 0.75, 1]:
        val = ymax - frac * (ymax - ymin)
        y = sy(val)
        elements.append(f'<line class="grid" x1="{left}" y1="{y:.1f}" x2="{left + plot_w}" y2="{y:.1f}"/>')
        elements.append(f'<text class="tick" x="{left - 10}" y="{y + 4:.1f}" text-anchor="end">{val:.2f}</text>')

    for x, mean, lo, hi, bin_label in zip(xs, means, lows, highs, agg["event_bin"].tolist()):
        px = sx(x)
        elements.append(f'<line class="ci" x1="{px:.1f}" y1="{sy(lo):.1f}" x2="{px:.1f}" y2="{sy(hi):.1f}"/>')
        elements.append(f'<line class="ci" x1="{px - 6:.1f}" y1="{sy(lo):.1f}" x2="{px + 6:.1f}" y2="{sy(lo):.1f}"/>')
        elements.append(f'<line class="ci" x1="{px - 6:.1f}" y1="{sy(hi):.1f}" x2="{px + 6:.1f}" y2="{sy(hi):.1f}"/>')
        elements.append(f'<text class="tick" x="{px:.1f}" y="{top + plot_h + 24}" text-anchor="middle">{PRETREND_LABELS[bin_label]}</text>')

    elements.append(f'<polyline class="line" points="{points}"/>')
    for x, mean in zip(xs, means):
        elements.append(f'<circle class="dot" cx="{sx(x):.1f}" cy="{sy(mean):.1f}" r="5"/>')

    elements.append(f'<text class="label" x="{left + plot_w / 2}" y="{height - 24}" text-anchor="middle">Months from legal retirement eligibility</text>')
    elements.append(f'<text class="label" transform="translate(24 {top + plot_h / 2}) rotate(-90)" text-anchor="middle">{html.escape(y_label)}</text>')
    elements.append("</svg>")
    target.write_text("\n".join(elements), encoding="utf-8")


def svg_bar_chart(rows: pd.DataFrame, target: Path) -> None:
    width, height = 760, 460
    left, right, top, bottom = 94, 36, 70, 64
    plot_w, plot_h = width - left - right, height - top - bottom
    countries = rows["country"].tolist()
    vals = rows["coef"].astype(float).tolist()
    ses = rows["se_cluster_person"].astype(float).tolist()
    lows = [v - 1.96 * se for v, se in zip(vals, ses)]
    highs = [v + 1.96 * se for v, se in zip(vals, ses)]
    xmin = min([0.0] + lows) - 0.03
    xmax = max(highs) + 0.03

    def sx(x: float) -> float:
        return scale(x, xmin, xmax, left, left + plot_w)

    def sy(i: int) -> float:
        if len(countries) == 1:
            return top + plot_h / 2
        return top + i * (plot_h / (len(countries) - 1))

    elements = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        svg_style(""),
        f'<rect x="0" y="0" width="{width}" height="{height}" fill="{PAPER}"/>',
        f'<rect x="{left}" y="{top}" width="{plot_w}" height="{plot_h}" rx="2" fill="{PANEL}"/>',
        f'<text class="title" x="{left}" y="34">First stage: legal eligibility and retirement</text>',
        f'<text class="subtitle" x="{left}" y="58">Outcome: reported retirement. Dots are coefficients and whiskers show 95% confidence intervals.</text>',
        f'<line class="axis" x1="{left}" y1="{top + plot_h}" x2="{left + plot_w}" y2="{top + plot_h}"/>',
        f'<line class="axis" x1="{left}" y1="{top}" x2="{left}" y2="{top + plot_h}"/>',
        f'<line class="zero" x1="{sx(0):.1f}" y1="{top}" x2="{sx(0):.1f}" y2="{top + plot_h}"/>',
    ]
    for val in [0.0, 0.1, 0.2, 0.3]:
        if xmin <= val <= xmax:
            x = sx(val)
            elements.append(f'<line class="grid" x1="{x:.1f}" y1="{top}" x2="{x:.1f}" y2="{top + plot_h}"/>')
            elements.append(f'<text class="tick" x="{x:.1f}" y="{top + plot_h + 24}" text-anchor="middle">{val:.2f}</text>')
    for i, (country, val, se) in enumerate(zip(countries, vals, ses)):
        y = sy(i)
        lo, hi = val - 1.96 * se, val + 1.96 * se
        elements.append(f'<line class="ci" x1="{sx(lo):.1f}" y1="{y:.1f}" x2="{sx(hi):.1f}" y2="{y:.1f}"/>')
        elements.append(f'<line class="ci" x1="{sx(lo):.1f}" y1="{y - 6:.1f}" x2="{sx(lo):.1f}" y2="{y + 6:.1f}"/>')
        elements.append(f'<line class="ci" x1="{sx(hi):.1f}" y1="{y - 6:.1f}" x2="{sx(hi):.1f}" y2="{y + 6:.1f}"/>')
        elements.append(f'<circle class="dot" cx="{sx(val):.1f}" cy="{y:.1f}" r="6"/>')
        elements.append(f'<text class="tick" x="{left - 10}" y="{y + 4:.1f}" text-anchor="end">{html.escape(country)}</text>')
        elements.append(f'<text class="tick" x="{sx(val) + 11:.1f}" y="{y + 4:.1f}">{val:.3f}</text>')
    elements.append(f'<text class="label" x="{left + plot_w / 2}" y="{height - 18}" text-anchor="middle">Coefficient on reported retirement</text>')
    elements.append("</svg>")
    target.write_text("\n".join(elements), encoding="utf-8")


def svg_spain_institutional_schedule(target: Path) -> None:
    schedule = pd.read_csv(OUT / "retirement_spain_legal_schedule.csv")
    schedule = schedule[schedule["calendar_year"].between(2012, 2027)].copy()
    schedule["ordinary_age"] = schedule["ordinary_age_years"] + schedule["ordinary_age_extra_months"] / 12.0
    schedule["long_career_threshold"] = (
        schedule["long_career_threshold_years"] + schedule["long_career_threshold_extra_months"] / 12.0
    )
    width, height = 900, 540
    left, right, top, bottom = 92, 96, 80, 76
    plot_w, plot_h = width - left - right, height - top - bottom
    years = schedule["calendar_year"].astype(float).tolist()
    age_vals = schedule["ordinary_age"].astype(float).tolist()
    threshold_vals = schedule["long_career_threshold"].astype(float).tolist()

    def sx(x: float) -> float:
        return scale(x, min(years), max(years), left, left + plot_w)

    def sy_left(y: float) -> float:
        return scale(y, 65, 67, top + plot_h, top)

    def sy_right(y: float) -> float:
        return scale(y, 35, 38.5, top + plot_h, top)

    age_points = " ".join(f"{sx(x):.1f},{sy_left(y):.1f}" for x, y in zip(years, age_vals))
    threshold_points = " ".join(f"{sx(x):.1f},{sy_right(y):.1f}" for x, y in zip(years, threshold_vals))
    elements = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        svg_style(""),
        f'<rect x="0" y="0" width="{width}" height="{height}" fill="{PAPER}"/>',
        f'<rect x="{left}" y="{top}" width="{plot_w}" height="{plot_h}" rx="2" fill="{PANEL}"/>',
        f'<text class="title" x="{left}" y="34">Spain pension reform schedule</text>',
        f'<text class="subtitle" x="{left}" y="58">Ordinary retirement age and long-career contribution threshold</text>',
        f'<rect x="{sx(2013):.1f}" y="{top}" width="{sx(2027) - sx(2013):.1f}" height="{plot_h}" fill="#edf2f7" opacity="0.5"/>',
        f'<line class="axis" x1="{left}" y1="{top + plot_h}" x2="{left + plot_w}" y2="{top + plot_h}"/>',
        f'<line class="axis" x1="{left}" y1="{top}" x2="{left}" y2="{top + plot_h}"/>',
        f'<line class="axis" x1="{left + plot_w}" y1="{top}" x2="{left + plot_w}" y2="{top + plot_h}"/>',
        f'<line class="zero" x1="{sx(2013):.1f}" y1="{top}" x2="{sx(2013):.1f}" y2="{top + plot_h}" stroke-dasharray="4 4"/>',
        f'<line class="zero" x1="{sx(2027):.1f}" y1="{top}" x2="{sx(2027):.1f}" y2="{top + plot_h}" stroke-dasharray="4 4"/>',
    ]
    for val in [65, 65.5, 66, 66.5, 67]:
        y = sy_left(val)
        elements.append(f'<line class="grid" x1="{left}" y1="{y:.1f}" x2="{left + plot_w}" y2="{y:.1f}"/>')
        elements.append(f'<text class="tick" x="{left - 10}" y="{y + 4:.1f}" text-anchor="end">{val:.1f}</text>')
    for val in [35, 36, 37, 38, 38.5]:
        y = sy_right(val)
        elements.append(f'<text class="tick" x="{left + plot_w + 10}" y="{y + 4:.1f}">{val:.1f}</text>')
    for year in years:
        if int(year) % 2 == 1:
            continue
        elements.append(f'<text class="tick" x="{sx(year):.1f}" y="{top + plot_h + 24}" text-anchor="middle">{int(year)}</text>')
    elements.append(f'<polyline class="age" points="{age_points}"/>')
    elements.append(f'<polyline class="thr" points="{threshold_points}"/>')
    for x, y1, y2 in zip(years, age_vals, threshold_vals):
        elements.append(f'<circle class="dot1" cx="{sx(x):.1f}" cy="{sy_left(y1):.1f}" r="4"/>')
        elements.append(f'<circle class="dot2" cx="{sx(x):.1f}" cy="{sy_right(y2):.1f}" r="4"/>')
    elements.append(f'<text class="label" transform="translate(24 {top + plot_h / 2}) rotate(-90)" text-anchor="middle">Ordinary retirement age</text>')
    elements.append(f'<text class="label" transform="translate({width - 42} {top + plot_h / 2}) rotate(90)" text-anchor="middle">Long-career threshold, years</text>')
    elements.append(f'<text class="label" x="{left + plot_w / 2}" y="{height - 22}" text-anchor="middle">Calendar year</text>')
    elements.append(f'<line class="age" x1="{left + 20}" y1="{top + 22}" x2="{left + 58}" y2="{top + 22}"/><text class="legend" x="{left + 66}" y="{top + 27}">Ordinary age</text>')
    elements.append(f'<line class="thr" x1="{left + 210}" y1="{top + 22}" x2="{left + 248}" y2="{top + 22}"/><text class="legend" x="{left + 256}" y="{top + 27}">Long-career threshold</text>')
    elements.append(f'<text class="note" x="{sx(2013) + 6:.1f}" y="{top + 18}">Phase-in begins</text>')
    elements.append(f'<text class="note" x="{sx(2027) + 6:.1f}" y="{top + 18}">Full phase-in</text>')
    elements.append("</svg>")
    target.write_text("\n".join(elements), encoding="utf-8")


def svg_eurod_robustness(target: Path) -> None:
    effects = pd.read_csv(OUT / "spain_effect_sizes.csv")
    placebo = pd.read_csv(OUT / "spain_placebo_thresholds.csv")
    rows = []
    keep_effects = [
        ("current_long_career_proxy", "age_floor_fe", "Main, age FE"),
        ("current_long_career_proxy", "age_month_fe", "Main, age-month FE"),
        ("current_long_career_proxy", "cohort_age_trend", "Main, cohort age trend"),
        ("current_long_career_proxy", "age_poly3", "Main, cubic age"),
        ("ordinary_age_only", "age_floor_fe", "Ordinary age only"),
        ("complete_jobepisodes_only", "age_floor_fe", "Complete episodes"),
        ("exclude_within_1yr_threshold", "age_floor_fe", "Exclude ambiguous"),
    ]
    for variant, spec, label in keep_effects:
        hit = effects[
            effects["variant"].eq(variant)
            & effects["control_spec"].eq(spec)
            & effects["outcome"].eq("eurod")
        ]
        if hit.empty:
            continue
        rows.append((label, float(hit["coef_in_sd"].iloc[0]), None, "main"))
    sd = float(effects[effects["variant"].eq("current_long_career_proxy")]["sd_outcome"].iloc[0])
    for placebo_name, spec, label in [
        ("placebo_24m_before_true_eligibility", "age_floor_fe", "Placebo 24m before"),
        ("placebo_24m_after_true_eligibility", "age_floor_fe", "Placebo 24m after"),
    ]:
        hit = placebo[
            placebo["placebo"].eq(placebo_name)
            & placebo["control_spec"].eq(spec)
            & placebo["outcome"].eq("eurod")
        ]
        if hit.empty:
            continue
        rows.append((label, float(hit["coef"].iloc[0]) / sd, float(hit["se"].iloc[0]) / sd, "placebo"))

    width, height = 900, 560
    left, right, top, bottom = 250, 52, 74, 52
    plot_w, plot_h = width - left - right, height - top - bottom
    vals = [r[1] for r in rows]
    ses = [r[2] for r in rows if r[2] is not None]
    xmin = min(vals + [v - 1.96 * s for (_, v, s, _) in rows if s is not None] + [0]) - 0.08
    xmax = max(vals + [v + 1.96 * s for (_, v, s, _) in rows if s is not None] + [0]) + 0.08

    def sx(x: float) -> float:
        return scale(x, xmin, xmax, left, left + plot_w)

    def sy(i: int) -> float:
        return top + 10 + i * ((plot_h - 20) / max(len(rows) - 1, 1))

    elements = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        svg_style(""),
        f'<rect x="0" y="0" width="{width}" height="{height}" fill="{PAPER}"/>',
        f'<rect x="{left}" y="{top}" width="{plot_w}" height="{plot_h}" rx="2" fill="{PANEL}"/>',
        f'<text class="title" x="{left}" y="34">EURO-D robustness in Spain</text>',
        f'<text class="subtitle" x="{left}" y="58">Coefficients in standard-deviation units. Main rows use the preferred coding; placebo rows include 95% CI.</text>',
        f'<line class="zero" x1="{sx(0):.1f}" y1="{top}" x2="{sx(0):.1f}" y2="{top + plot_h}" stroke-dasharray="5 5"/>',
        f'<line class="axis" x1="{left}" y1="{top + plot_h}" x2="{left + plot_w}" y2="{top + plot_h}"/>',
    ]
    elements.append(f'<text class="section" x="{left}" y="{top - 18}">Main specifications</text>')
    separator_y = top + 10 + 7 * ((plot_h - 20) / max(len(rows) - 1, 1)) + 10
    elements.append(f'<line class="grid" x1="{left}" y1="{separator_y:.1f}" x2="{left + plot_w}" y2="{separator_y:.1f}"/>')
    for val in [-0.4, -0.3, -0.2, -0.1, 0.0, 0.1]:
        if xmin <= val <= xmax:
            x = sx(val)
            elements.append(f'<line class="grid" x1="{x:.1f}" y1="{top - 4}" x2="{x:.1f}" y2="{top + plot_h + 18}"/>')
            elements.append(f'<text class="tick" x="{x:.1f}" y="{top + plot_h + 38}" text-anchor="middle">{val:.1f}</text>')
    for i, (label, val, se, kind) in enumerate(rows):
        y = sy(i)
        if i == 7:
            elements.append(f'<text class="section" x="{left}" y="{y - 8:.1f}">Placebo thresholds</text>')
        if se is not None:
            lo, hi = val - 1.96 * se, val + 1.96 * se
            elements.append(f'<line class="ci" x1="{sx(lo):.1f}" y1="{y:.1f}" x2="{sx(hi):.1f}" y2="{y:.1f}"/>')
        elements.append(f'<circle class="{kind}" cx="{sx(val):.1f}" cy="{y:.1f}" r="6"/>')
        elements.append(f'<text class="tick" x="{left - 12}" y="{y + 4:.1f}" text-anchor="end">{html.escape(label)}</text>')
        elements.append(f'<text class="tick" x="{sx(val) + 10:.1f}" y="{y + 4:.1f}">{val:.2f}</text>')
    elements.append(f'<text class="label" x="{left + plot_w / 2}" y="{height - 14}" text-anchor="middle">EURO-D coefficient / SD</text>')
    elements.append("</svg>")
    target.write_text("\n".join(elements), encoding="utf-8")


def latex_escape(text: str) -> str:
    replacements = {
        "\\": r"\textbackslash{}",
        "&": r"\&",
        "%": r"\%",
        "$": r"\$",
        "#": r"\#",
        "_": r"\_",
        "{": r"\{",
        "}": r"\}",
        "~": r"\textasciitilde{}",
        "^": r"\textasciicircum{}",
    }
    return "".join(replacements.get(ch, ch) for ch in text)


def markdown_to_latex(md: str) -> str:
    lines = md.splitlines()
    out: list[str] = []
    i = 0
    in_itemize = False
    in_enumerate = False

    def close_lists() -> None:
        nonlocal in_itemize, in_enumerate
        if in_itemize:
            out.append(r"\end{itemize}")
            in_itemize = False
        if in_enumerate:
            out.append(r"\end{enumerate}")
            in_enumerate = False

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        if not stripped:
            close_lists()
            out.append("")
            i += 1
            continue
        if stripped.startswith("# "):
            close_lists()
            i += 1
            continue
        if stripped.startswith("## "):
            close_lists()
            title = re.sub(r"^\d+\.\s*", "", stripped[3:])
            if title.lower() == "abstract":
                out.append(r"\begin{abstract}")
                i += 1
                paras = []
                keywords = ""
                while i < len(lines) and not lines[i].startswith("## "):
                    if lines[i].strip().lower().startswith("keywords:"):
                        keywords = lines[i].strip()
                    elif lines[i].strip():
                        paras.append(lines[i].strip())
                    i += 1
                out.append(latex_escape(" ".join(paras)))
                out.append(r"\end{abstract}")
                if keywords:
                    out.append(r"\noindent\textbf{Keywords:} " + latex_escape(keywords.removeprefix("Keywords:").strip()))
                    out.append("")
                continue
            out.append(r"\section{" + latex_escape(title) + "}")
            i += 1
            continue
        if stripped.startswith("### "):
            close_lists()
            title = re.sub(r"^\d+\.\d+\s*", "", stripped[4:])
            out.append(r"\subsection{" + latex_escape(title) + "}")
            i += 1
            continue
        if stripped.startswith("```"):
            close_lists()
            out.append(r"\begin{verbatim}")
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                out.append(lines[i])
                i += 1
            out.append(r"\end{verbatim}")
            i += 1
            continue
        if stripped.startswith("|") and i + 1 < len(lines) and lines[i + 1].strip().startswith("|"):
            close_lists()
            table_lines = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                table_lines.append(lines[i].strip())
                i += 1
            headers = [latex_escape(c.strip()) for c in table_lines[0].strip("|").split("|")]
            body = table_lines[2:]
            out.append(r"\begin{table}[htbp]")
            out.append(r"\centering")
            out.append(r"\small")
            out.append(r"\begin{tabular}{" + "l" * len(headers) + "}")
            out.append(r"\toprule")
            out.append(" & ".join(headers) + r" \\")
            out.append(r"\midrule")
            for row in body:
                cells = [latex_escape(c.strip()) for c in row.strip("|").split("|")]
                out.append(" & ".join(cells) + r" \\")
            out.append(r"\bottomrule")
            out.append(r"\end{tabular}")
            out.append(r"\end{table}")
            continue
        if stripped.startswith("- "):
            if not in_itemize:
                close_lists()
                out.append(r"\begin{itemize}")
                in_itemize = True
            out.append(r"\item " + latex_escape(stripped[2:]))
            i += 1
            continue
        ordered = re.match(r"^\d+\.\s+(.*)$", stripped)
        if ordered:
            if not in_enumerate:
                close_lists()
                out.append(r"\begin{enumerate}")
                in_enumerate = True
            out.append(r"\item " + latex_escape(ordered.group(1)))
            i += 1
            continue
        if stripped.startswith(">"):
            close_lists()
            out.append(r"\begin{quote}")
            out.append(latex_escape(stripped.lstrip("> ").strip()))
            out.append(r"\end{quote}")
            i += 1
            continue
        close_lists()
        paragraph = [stripped]
        i += 1
        while i < len(lines) and lines[i].strip() and not lines[i].startswith("#") and not lines[i].strip().startswith(("-", "|", ">", "```")) and not re.match(r"^\d+\.\s+", lines[i].strip()):
            paragraph.append(lines[i].strip())
            i += 1
        out.append(latex_escape(" ".join(paragraph)))
    close_lists()
    return "\n".join(out)


def build_figures() -> None:
    FIGS.mkdir(exist_ok=True)
    panel = pd.read_csv(OUT / "retirement_first_stage_de_es_fr_panel.csv")
    spain_panel = panel[panel["country_name"].eq("Spain")].copy()
    events = pd.read_csv(OUT / "eligibility_month_event_study_results.csv")
    first_stage = pd.read_csv(OUT / "retirement_first_stage_de_es_fr_results.csv")
    svg_spain_institutional_schedule(FIGS / "figure_spain_institutional_schedule.svg")
    if (OUT / "spain_effect_sizes.csv").exists() and (OUT / "spain_placebo_thresholds.csv").exists():
        svg_eurod_robustness(FIGS / "figure_spain_eurod_robustness.svg")
    svg_window_mean_plot(
        spain_panel,
        "eurod",
        FIGS / "figure_spain_eurod_pretrend_levels.svg",
        "Spain: EURO-D levels by time to eligibility",
        "Raw means with 95% confidence intervals. Four pre-eligibility windows are shown separately.",
        "EURO-D mean",
    )
    retired_rows = first_stage[first_stage["outcome"].eq("retired")].copy()
    svg_bar_chart(retired_rows, FIGS / "figure_1_first_stage.svg")
    for outcome, title, y_label in [
        ("retired", "Spain: retirement around legal eligibility", "Coefficient on event-time bin"),
        ("eurod", "Spain: depressive symptoms around legal eligibility", "EURO-D coefficient"),
        ("adl", "Spain: ADL limitations around legal eligibility", "ADL coefficient"),
    ]:
        rows = events[events["country"].eq("Spain") & events["outcome"].eq(outcome)].copy()
        rows = rows[rows["event_bin"].isin(EVENT_ORDER)]
        svg_line_plot(
            rows,
            title,
            "Reference period: 12 to 7 months before eligibility. Bars show 95% CI.",
            y_label,
            FIGS / f"figure_spain_{outcome}_event_study.svg",
        )


def build_latex(source_path: Path = SOURCE_MD, target_path: Path = LATEX_OUT) -> None:
    md = source_path.read_text(encoding="utf-8")
    title = next((line[2:].strip() for line in md.splitlines() if line.startswith("# ")), "Manuscript")
    content = markdown_to_latex(md)
    figure_block = r"""
\begin{figure}[htbp]
\centering
\includegraphics[width=0.82\textwidth]{figures/figure_spain_institutional_schedule.svg}
\caption{Spanish pension reform schedule.}
\end{figure}

\begin{figure}[htbp]
\centering
\includegraphics[width=0.82\textwidth]{figures/figure_1_first_stage.svg}
\caption{Legal retirement eligibility and reported retirement.}
\end{figure}

\begin{figure}[htbp]
\centering
\includegraphics[width=0.82\textwidth]{figures/figure_spain_retired_event_study.svg}
\caption{Event-study estimates for reported retirement in Spain.}
\end{figure}

\begin{figure}[htbp]
\centering
\includegraphics[width=0.82\textwidth]{figures/figure_spain_eurod_event_study.svg}
\caption{Event-study estimates for EURO-D depressive symptoms in Spain.}
\end{figure}

\begin{figure}[htbp]
\centering
\includegraphics[width=0.82\textwidth]{figures/figure_spain_adl_event_study.svg}
\caption{Event-study estimates for ADL limitations in Spain.}
\end{figure}

\begin{figure}[htbp]
\centering
\includegraphics[width=0.82\textwidth]{figures/figure_spain_eurod_robustness.svg}
\caption{EURO-D robustness and placebo thresholds in Spain.}
\end{figure}
"""
    tex = r"""\documentclass[11pt,a4paper]{article}
\usepackage[margin=1in]{geometry}
\usepackage{booktabs}
\usepackage{graphicx}
\usepackage{setspace}
\usepackage{natbib}
\usepackage{hyperref}
\usepackage{caption}
\usepackage{float}
\onehalfspacing
\hypersetup{colorlinks=true, linkcolor=black, citecolor=black, urlcolor=blue}

\title{""" + latex_escape(title) + r"""}
\author{}
\date{\today}

\begin{document}
\maketitle
""" + "\n" + content.replace(r"\section{6. Results}", figure_block + "\n" + r"\section{6. Results}") + "\n" + r"""
\bibliographystyle{apalike}
% \bibliography{references}
\end{document}
"""
    target_path.write_text(tex, encoding="utf-8")


def simple_html_from_markdown(source_path: Path) -> str:
    from render_markdown_html import render_markdown

    return render_markdown(source_path.read_text(encoding="utf-8"))


def build_latex_style_html(source_path: Path = SOURCE_MD, target_path: Path = HTML_OUT) -> None:
    if source_path == SOURCE_MD and (DOCS / "manuscript_retirement_eligibility_mental_health_draft.html").exists():
        source = (DOCS / "manuscript_retirement_eligibility_mental_health_draft.html").read_text(encoding="utf-8")
        body_match = re.search(r"<main>\s*(.*)\s*</main>", source, flags=re.S)
        body = body_match.group(1) if body_match else source
    else:
        body = simple_html_from_markdown(source_path)
    figure_html = """
<figure><img src="figures/figure_spain_institutional_schedule.svg" alt="Spain pension reform schedule"><figcaption>Figure 1. Spanish pension reform schedule.</figcaption></figure>
<figure><img src="figures/figure_1_first_stage.svg" alt="First stage"><figcaption>Figure 2. Legal retirement eligibility and reported retirement.</figcaption></figure>
<figure><img src="figures/figure_spain_retired_event_study.svg" alt="Retirement event study"><figcaption>Figure 3. Retirement around legal eligibility in Spain.</figcaption></figure>
<figure><img src="figures/figure_spain_eurod_event_study.svg" alt="EURO-D event study"><figcaption>Figure 4. Depressive symptoms around legal eligibility in Spain.</figcaption></figure>
<figure><img src="figures/figure_spain_adl_event_study.svg" alt="ADL event study"><figcaption>Figure 5. ADL limitations around legal eligibility in Spain.</figcaption></figure>
<figure><img src="figures/figure_spain_eurod_robustness.svg" alt="EURO-D robustness"><figcaption>Figure 6. EURO-D robustness and placebo thresholds in Spain.</figcaption></figure>
"""
    body = body.replace("<h2>6. Results</h2>", figure_html + "\n<h2>6. Results</h2>")
    html_doc = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Legal Retirement Eligibility and Mental Health</title>
<style>
body {{ margin:0; background:#f0f0ec; color:#111; font-family: Georgia, 'Times New Roman', serif; }}
main {{ max-width: 780px; margin: 32px auto; background: #fff; padding: 64px 72px; box-shadow: 0 10px 32px rgba(0,0,0,.12); }}
h1 {{ font-size: 2rem; line-height:1.18; text-align:center; font-weight:600; margin: 0 0 30px; }}
h2 {{ font-size:1.35rem; margin:34px 0 12px; font-weight:600; }}
h3 {{ font-size:1.08rem; margin:24px 0 10px; font-weight:600; }}
p {{ font-size: 1.02rem; line-height:1.68; text-align: justify; margin: 0 0 14px; }}
blockquote {{ margin:18px 28px; font-style: italic; }}
table {{ width:100%; border-collapse:collapse; margin:18px 0 24px; font-size:.92rem; }}
th,td {{ border-top:1px solid #222; padding:7px 8px; text-align:left; }}
tr:last-child td {{ border-bottom:1px solid #222; }}
th {{ font-weight:600; }}
ul,ol {{ line-height:1.62; }}
code {{ font-family: 'Courier New', monospace; font-size:.92em; }}
pre {{ padding:14px; background:#f6f6f2; border:1px solid #d5d5cc; overflow:auto; }}
figure {{ margin: 34px 0; page-break-inside: avoid; }}
figure img {{ width: 100%; height: auto; border: 1px solid #ddd; }}
figcaption {{ font-size:.92rem; text-align:center; margin-top:8px; color:#333; }}
@media print {{ body {{ background:#fff; }} main {{ margin:0; box-shadow:none; padding:0; max-width:none; }} }}
</style>
</head>
<body><main>{body}</main></body>
</html>
"""
    target_path.write_text(html_doc, encoding="utf-8")


def main() -> None:
    build_figures()
    build_latex()
    build_latex_style_html()
    build_latex(REVISED_MD, REVISED_LATEX_OUT)
    build_latex_style_html(REVISED_MD, REVISED_HTML_OUT)
    build_latex(COMPACT_MD, COMPACT_LATEX_OUT)
    build_latex_style_html(COMPACT_MD, COMPACT_HTML_OUT)
    print(FIGS)
    print(LATEX_OUT)
    print(HTML_OUT)
    print(REVISED_LATEX_OUT)
    print(REVISED_HTML_OUT)
    print(COMPACT_LATEX_OUT)
    print(COMPACT_HTML_OUT)


if __name__ == "__main__":
    main()
