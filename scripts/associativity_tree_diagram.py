"""Renders docs/diagrams/associativity-tree.png: the AST the parser builds
for `8 - 2 - 1`, showing why it means (8 - 2) - 1 and not 8 - (2 - 1).

Run: python scripts/associativity_tree_diagram.py
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

OUT = Path(__file__).resolve().parent.parent / "docs" / "diagrams" / "associativity-tree.png"

MONO = "DejaVu Sans Mono"
SANS = "DejaVu Sans"
EDGE = "#222222"
OP_COLOR = "#fdeec2"
NUM_COLOR = "#e9ddf7"


def node(ax, cx, cy, label, color, w=1.6, h=0.75):
    ax.add_patch(
        FancyBboxPatch(
            (cx - w / 2, cy - h / 2),
            w,
            h,
            boxstyle="round,pad=0.02,rounding_size=0.08",
            linewidth=1.6,
            edgecolor=EDGE,
            facecolor=color,
            zorder=3,
        )
    )
    ax.text(
        cx, cy, label, ha="center", va="center", fontsize=13, fontweight="bold",
        fontfamily=MONO, color="#111111", zorder=4,
    )


def edge(ax, p0, p1):
    ax.add_patch(
        FancyArrowPatch(p0, p1, arrowstyle="-", linewidth=1.5, color="#555555", zorder=2)
    )


def main() -> None:
    fig, ax = plt.subplots(figsize=(8.1, 5.2))
    ax.set_xlim(0, 8.1)
    ax.set_ylim(0, 5.2)
    ax.axis("off")

    ax.text(
        4.35, 4.95, "parsing  8 - 2 - 1", ha="center", va="top", fontsize=12,
        fontstyle="italic", fontfamily=SANS, color="#444444",
    )

    y_root, y_mid, y_leaf = 3.9, 2.55, 1.2

    node(ax, 4.35, y_root, "BinOp '-'", OP_COLOR, w=2.1)
    node(ax, 2.5, y_mid, "BinOp '-'", OP_COLOR, w=2.1)
    node(ax, 6.2, y_mid, "Number 1", NUM_COLOR, w=1.9)
    node(ax, 1.5, y_leaf, "Number 8", NUM_COLOR, w=1.9)
    node(ax, 3.6, y_leaf, "Number 2", NUM_COLOR, w=1.9)

    edge(ax, (4.35 - 0.8, y_root - 0.3), (2.5, y_mid + 0.38))
    edge(ax, (4.35 + 0.8, y_root - 0.3), (6.2, y_mid + 0.38))
    edge(ax, (2.5 - 0.65, y_mid - 0.38), (1.5, y_leaf + 0.38))
    edge(ax, (2.5 + 0.65, y_mid - 0.38), (3.6, y_leaf + 0.38))

    ax.text(
        4.35, 0.35,
        "the while loop in parse_expr builds left to right, so the left child\n"
        "keeps absorbing earlier terms: (8 - 2) first, then that result - 1",
        ha="center", va="center", fontsize=10.5, fontstyle="italic",
        fontfamily=SANS, color="#444444",
    )

    fig.tight_layout(pad=0.4)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, dpi=220, facecolor="white")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
