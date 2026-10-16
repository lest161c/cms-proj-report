#!/usr/bin/env python3
"""Generate the report's learned-feature comparison figure (SPEC 0033 S8 / T14).

Two-panel bar chart of AOGM for our DynaCLR ScaledCNN+BN encoder against the
reference's published rows, on Bacteria (vanvliet) and DeepCell (linear axes;
values are the mean across the test videos, the reference's Tables 3.4/3.5
convention). Data: Achard's thesis Tables 3.4/3.5 (reference) and our Et-Ultra
runs (SPEC 0033; `benchmark_ssl/results/etultra_eval/`); see labbook E19 for the
aggregation-convention correction (Bacteria 8.81, DeepCell 26.9).

Run from the repository root:
    benchmark_ssl/.venv/bin/python report/scripts/generate_feature_injection_figure.py
Writes report/figs/18_feature_injection_comparison.{pdf,png} + a .meta.json sidecar.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

REPORT = Path(__file__).resolve().parents[1]
OUT = REPORT / "figs" / "18_feature_injection_comparison.pdf"

# Okabe-Ito slots, matching the report style.
OKABE = {"black": "#000000", "orange": "#E69F00", "skyblue": "#56B4E9",
         "green": "#009E73", "blue": "#0072B2", "vermilion": "#D55E00"}

# AOGM (lower is better). "ours" is our DynaCLR ScaledCNN+BN (mean over 3 seeds).
BACTERIA = [
    ("ours", 8.81, OKABE["vermilion"]),
    ("SAM2.1", 7.00, OKABE["blue"]),
    ("WRFEAT-DO", 11.25, OKABE["green"]),
    ("CoTracker3", 20.81, OKABE["skyblue"]),
    ("General-2D", 49.58, OKABE["orange"]),
]
DEEpCELL = [
    ("ours", 26.9, OKABE["vermilion"]),
    ("SAM2.1", 19.93, OKABE["blue"]),
    ("WRFEAT-DO", 19.31, OKABE["green"]),
    ("CoTracker3", 18.62, OKABE["skyblue"]),
    ("General-2D", 23.04, OKABE["orange"]),
]


def _panel(ax, rows, title):
    """Draw one AOGM bar panel (linear axis; value = mean across test videos)."""
    labels = [name for name, _, _ in rows]
    values = [value for _, value, _ in rows]
    colors = [color for _, _, color in rows]
    x = np.arange(len(rows))
    ax.bar(x, values, color=colors, width=0.62)
    ax.set_xticks(x)
    ax.set_xticklabels(labels, rotation=20, ha="right", fontsize=7)
    ax.set_ylabel("AOGM")
    ax.set_title(title, fontsize=9, pad=8)
    ax.set_ylim(0, max(values) * 1.20)
    for xi, value in zip(x, values):
        ax.text(xi, value, f"{value:g}", ha="center", va="bottom", fontsize=7)
    ax.spines[["top", "right"]].set_visible(False)


def main() -> int:
    """Render the figure and write the sidecar."""
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.0))
    _panel(axes[0], BACTERIA, "Bacteria (in-domain)")
    _panel(axes[1], DEEpCELL, "DeepCell (held out)")
    fig.tight_layout()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, dpi=200)
    plt.close(fig)

    meta = {
        "figure": "18_feature_injection_comparison",
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "generator": "report/scripts/generate_feature_injection_figure.py",
        "sources": [
            "papers/cyril_thesis.txt (Tables 3.4/3.5 reference rows)",
            "benchmark_ssl/results/etultra_eval/{bacteria,deepcell}_summary_mean_std.csv",
        ],
        "values": {
            "bacteria": {name.replace("\n", " "): value for name, value, _ in BACTERIA},
            "deepcell": {name.replace("\n", " "): value for name, value, _ in DEEpCELL},
        },
        "note": "AOGM per model, mean across the test videos (his Tables 3.4/3.5 convention); ours = DynaCLR ScaledCNN+BN, 3 seeds.",
    }
    OUT.with_suffix(".meta.json").write_text(json.dumps(meta, indent=2))
    print(f"Wrote {OUT} and sidecar")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
