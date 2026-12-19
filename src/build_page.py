"""Builds the Pages site from outputs/: docs/index.html (the 3D habit garden game and story)
and docs/evidence.html (the full chart explorer). Run after analysis.py."""
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"


def main():
    data = {
        "summary": json.loads((OUT / "summary.json").read_text()),
        "signals": pd.read_csv(OUT / "early_signals.csv").round(2).to_dict("records"),
        "cadence": pd.read_csv(OUT / "cadence_segments.csv").round(2).to_dict("records"),
        "replenish": pd.read_csv(OUT / "replenishment_top_products.csv").round(1).to_dict("records"),
        "timers": pd.read_csv(OUT / "personal_vs_generic_timer.csv").round(2).to_dict("records"),
        "timing": pd.read_csv(OUT / "order_timing_dow_hour.csv", index_col=0).round(3).values.tolist(),
    }
    blob = json.dumps(data, separators=(",", ":"))
    (ROOT / "docs").mkdir(exist_ok=True)
    for src, dst in (("game_template.html", "index.html"), ("page_template.html", "evidence.html")):
        html = (ROOT / "src" / src).read_text().replace("/*DATA*/null", blob)
        (ROOT / "docs" / dst).write_text(html)
        print("wrote docs/" + dst, len(html) // 1024, "KB")


if __name__ == "__main__":
    main()
