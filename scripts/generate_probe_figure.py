#!/usr/bin/env python3
"""Schematic of the MLP edge-probe scorer (report methodology section).

Replaces the inline ``Linear(2D,128) -> ReLU -> Linear(128,1)`` notation
with a diagram: anchor and candidate embeddings are concatenated, scored
by the shared two-layer perceptron per candidate, and the K candidate
scores are normalized by a softmax into the candidate distribution.

No data inputs; the diagram is defined entirely in this source. Style:
shared betterplots ``set_style`` (Okabe-Ito palette, guideline §5/§6).
Output: ``report-shorten/figs/probe_mlp.{pdf,svg}`` plus the
``.meta.json`` sidecar. Deterministic.

Run from the repository root::

    python3 report-shorten/scripts/generate_probe_figure.py
"""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "betterplots"))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from betterplots import palette, set_style

set_style(usetex=False, colors="okabe-ito", despine=True,
          font_size=8.5, label_size=8.5, tick_size=7.5, legend_font_size=7.5)

FIGS = REPO_ROOT / "report-shorten" / "figs"
TEXT = "#262626"
EDGE = "#262626"
BLUE = palette.BLUE
VERMILION = palette.VERMILION
GREEN = palette.GREEN

# (x, y, w, h, text, edge colour); two-line labels keep the text inside
BOXES = [
    (0.000, 0.57, 0.140, 0.30, "anchor $z_i^t$", EDGE),
    (0.000, 0.13, 0.140, 0.30, "candidate $z_j^{t+1}$", EDGE),
    (0.170, 0.32, 0.100, 0.36, "concat\n$(2D)$", EDGE),
    (0.300, 0.32, 0.130, 0.36, "Linear\n$2D{\\to}128$", BLUE),
    (0.460, 0.32, 0.070, 0.36, "ReLU", BLUE),
    (0.560, 0.32, 0.130, 0.36, "Linear\n$128{\\to}1$", BLUE),
    (0.720, 0.32, 0.090, 0.36, "$K$\nscores", VERMILION),
    (0.840, 0.32, 0.160, 0.36, "candidate\ndistribution", GREEN),
]


def box(ax, x, y, w, h, label, edge):
    """Rounded box with centred label."""
    ax.add_patch(FancyBboxPatch(
        (x, y), w, h, boxstyle="round,pad=0.004,rounding_size=0.02",
        linewidth=0.8, edgecolor=edge, facecolor="white", zorder=3))
    ax.text(x + w / 2, y + h / 2, label, ha="center", va="center",
            fontsize=6.4, color=TEXT, zorder=4)


def arrow(ax, x0, y0, x1, y1):
    """Thin connector arrow, drawn above the boxes."""
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0), zorder=5,
                arrowprops=dict(arrowstyle="-|>", lw=0.9, color=EDGE,
                                shrinkA=1.5, shrinkB=1.5, mutation_scale=7))


def main() -> None:
    """Render the probe schematic into ``report-shorten/figs``."""
    fig, ax = plt.subplots(figsize=(4.8, 1.45))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    for x, y, w, h, label, edge in BOXES:
        box(ax, x, y, w, h, label, edge)
    cy = 0.50
    arrow(ax, 0.140, 0.72, 0.170, cy)   # anchor -> concat
    arrow(ax, 0.140, 0.28, 0.170, cy)   # candidate -> concat
    arrow(ax, 0.270, cy, 0.300, cy)     # concat -> Linear
    arrow(ax, 0.430, cy, 0.460, cy)     # Linear -> ReLU
    arrow(ax, 0.530, cy, 0.560, cy)     # ReLU -> Linear
    arrow(ax, 0.690, cy, 0.720, cy)     # Linear -> scores
    arrow(ax, 0.810, cy, 0.840, cy)     # scores -> distribution
    ax.text(0.705, 0.78, "$\\times\\,K$ candidates", ha="center", fontsize=6.2,
            color=TEXT)
    ax.text(0.815, 0.14, "softmax over $K$", ha="center", fontsize=6.2,
            color=TEXT)
    ax.text(0.480, 0.14, "shared weights across candidates", ha="center",
            fontsize=6.2, color=TEXT, style="italic")
    FIGS.mkdir(parents=True, exist_ok=True)
    name = "probe_mlp"
    fig.savefig(FIGS / f"{name}.pdf", bbox_inches="tight")
    fig.savefig(FIGS / f"{name}.svg", bbox_inches="tight", dpi=150)
    plt.close(fig)
    sidecar = {
        "figure": name,
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "generator": "report-shorten/scripts/generate_probe_figure.py",
        "sources": ["schematic defined in the generator source; no data inputs"],
        "values": "diagram geometry defined in generate_probe_figure.py",
    }
    (FIGS / f"{name}.meta.json").write_text(json.dumps(sidecar, indent=2) + "\n")
    print(f"  ✓ {name}.pdf + .svg + .meta.json written to {FIGS}")


if __name__ == "__main__":
    main()
