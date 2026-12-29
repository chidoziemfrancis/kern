"""Renders docs/diagrams/precedence-tree.png: the AST the parser builds for
`1 + 2 * 3`, showing why expr/term/factor nesting gives `2 * 3` before `+`.

Run: python scripts/precedence_tree_diagram.py
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

OUT = Path(__file__).resolve().parent.parent / "docs" / "diagrams" / "precedence-tree.png"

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
        cx,
        cy,
        label,
        ha="center",
        va="center",
        fontsize=13,
        fontweight="bold",
        fontfamily=MONO,
        color="#111111",
        zorder=4,
    )


def edge(ax, p0, p1):
    ax.add_patch(
        FancyArrowPatch(
            p0, p1, arrowstyle="-", linewidth=1.5, color="#555555", zorder=2,
        )
    )


def main() -> None:
    fig, ax = plt.subplots(figsize=(7.5, 5.2))
    ax.set_xlim(0, 7.5)
    ax.set_ylim(0, 5.2)
    ax.axis("off")

    ax.text(
        3.75,
        4.95,
        "parsing  1 + 2 * 3",
        ha="center",
        va="top",
        fontsize=12,
        fontstyle="italic",
        fontfamily=SANS,
        color="#444444",
    )

    y_root, y_mid, y_leaf = 3.9, 2.55, 1.2

    node(ax, 3.75, y_root, "BinOp '+'", OP_COLOR, w=2.1)
    node(ax, 1.6, y_mid, "Number 1", NUM_COLOR, w=1.9)
    node(ax, 5.4, y_mid, "BinOp '*'", OP_COLOR, w=2.1)
    node(ax, 4.3, y_leaf, "Number 2", NUM_COLOR, w=1.9)
    node(ax, 6.5, y_leaf, "Number 3", NUM_COLOR, w=1.9)

    edge(ax, (3.75 - 0.8, y_root - 0.3), (1.6, y_mid + 0.38))
    edge(ax, (3.75 + 0.8, y_root - 0.3), (5.4, y_mid + 0.38))
    edge(ax, (5.4 - 0.7, y_mid - 0.38), (4.3, y_leaf + 0.38))
    edge(ax, (5.4 + 0.7, y_mid - 0.38), (6.5, y_leaf + 0.38))

    ax.text(
        3.75,
        0.35,
        "term sits below expr, so '*' is parsed, and evaluated, before '+' ever sees it",
        ha="center",
        va="center",
        fontsize=10.5,
        fontstyle="italic",
        fontfamily=SANS,
        color="#444444",
    )

    fig.tight_layout(pad=0.4)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, dpi=220, facecolor="white")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
