from pathlib import Path


ROOT = Path(__file__).resolve().parent
TERMS = ["attrit", "mort", "ipcw", "surviv", "censor", "dead", "death", "composite", "muerto"]


def main() -> None:
    print("New heterogeneity figures")
    fig_dir = ROOT / "viudedad DiD" / "a. salidas_paper" / "figures"
    for p in sorted(fig_dir.glob("figure_heterogeneity_*")):
        print(p.relative_to(ROOT))

    print("\nFiles suggesting attrition/survival/robustness")
    for p in sorted(ROOT.rglob("*")):
        if not p.is_file():
            continue
        s = str(p.relative_to(ROOT)).lower()
        if any(term in s for term in TERMS):
            print(p.relative_to(ROOT))

    print("\nScript references")
    for p in sorted(list((ROOT / "scripts").glob("*.py")) + list(ROOT.glob("*.py"))):
        try:
            text = p.read_text(encoding="utf-8", errors="ignore").lower()
        except OSError:
            continue
        hits = [term for term in TERMS if term in text]
        if hits:
            print(f"{p.relative_to(ROOT)}: {', '.join(hits)}")


if __name__ == "__main__":
    main()
