"""Renders docs/diagrams/architecture.png as clean, labelled boxes (Graphviz /
SQLite-architecture style) instead of a hand-drawn Excalidraw sketch.

Run: python scripts/architecture_diagram.py
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle

OUT = Path(__file__).resolve().parent.parent / "docs" / "diagrams" / "architecture.png"

FONT = "DejaVu Sans"
BOX_W, BOX_H = 2.6, 0.62
STEP = 1.05  # vertical distance between stacked box centres
PANEL_LABEL_GAP = 0.55  # clearance above a panel's first box, for its label
PANEL_BOTTOM_PAD = 0.28

FRONTEND = "#cfe3fb"
BACKEND = "#d2ecd6"
SYMTAB = "#e9ddf7"
IO = "#fdf1c0"
PANEL_FRONTEND = "#eaf3fd"
PANEL_BACKEND = "#eaf8ec"
EDGE = "#222222"


def box(ax, cx, cy, label, color, w=BOX_W, h=BOX_H, fontsize=11.5, weight="bold"):
    ax.add_patch(
        FancyBboxPatch(
            (cx - w / 2, cy - h / 2),
            w,
            h,
            boxstyle="round,pad=0.02,rounding_size=0.06",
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
        fontsize=fontsize,
        fontweight=weight,
        fontfamily=FONT,
        zorder=4,
    )


def panel(ax, x0, top_box_cy, bottom_box_cy, x1, label, color):
    y1 = top_box_cy + BOX_H / 2 + PANEL_LABEL_GAP
    y0 = bottom_box_cy - BOX_H / 2 - PANEL_BOTTOM_PAD
    ax.add_patch(
        Rectangle(
            (x0, y0),
            x1 - x0,
            y1 - y0,
            linewidth=1.3,
            linestyle=(0, (5, 3)),
            edgecolor="#555555",
            facecolor=color,
            zorder=1,
        )
    )
    ax.text(
        x0 + 0.15,
        y1 - 0.2,
        label,
        ha="left",
        va="top",
        fontsize=10.5,
        fontstyle="italic",
        fontweight="bold",
        fontfamily=FONT,
        color="#444444",
        zorder=2,
    )
    return y0, y1


def arrow(ax, p0, p1, label=None, label_dx=0.18, label_dy=0.0):
    ax.add_patch(
        FancyArrowPatch(
            p0,
            p1,
            arrowstyle="-|>",
            mutation_scale=16,
            linewidth=1.6,
            color=EDGE,
            zorder=2,
        )
    )
    if label:
        mx, my = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
        ax.text(
            mx + label_dx,
            my + label_dy,
            label,
            ha="left",
            va="center",
            fontsize=9.5,
            fontfamily=FONT,
            fontstyle="italic",
            color="#333333",
            zorder=5,
        )


def main() -> None:
    fig, ax = plt.subplots(figsize=(7.4, 12.2))
    ax.set_xlim(0, 7.4)
    ax.set_ylim(0, 12.2)
    ax.axis("off")

    cx_main = 2.8
    cx_side = 5.9

    # --- Source program ---
    y_source = 11.75
    box(ax, cx_main, y_source, "Source program\n(.mml file)", IO, fontsize=11)

    # --- Frontend stack ---
    y_lexer = y_source - 1.4
    y_parser = y_lexer - STEP
    y_semantic = y_parser - STEP

    panel(ax, 0.9, y_lexer, y_semantic, 4.7, "FRONTEND (Dozie)", PANEL_FRONTEND)

    box(ax, cx_main, y_lexer, "Lexical analyser", FRONTEND)
    box(ax, cx_main, y_parser, "Syntax analyser", FRONTEND)
    box(ax, cx_main, y_semantic, "Semantic analyser", FRONTEND)

    arrow(ax, (cx_main, y_source - BOX_H / 2), (cx_main, y_lexer + BOX_H / 2), "characters")
    arrow(ax, (cx_main, y_lexer - BOX_H / 2), (cx_main, y_parser + BOX_H / 2), "tokens")
    arrow(ax, (cx_main, y_parser - BOX_H / 2), (cx_main, y_semantic + BOX_H / 2), "AST")

    # --- Symbol table (side box, cross-linked like SQLite's compiler link) ---
    y_symtab = y_semantic
    box(ax, cx_side, y_symtab, "Symbol\ntable", SYMTAB, w=1.9)
    arrow(
        ax,
        (cx_main + BOX_W / 2, y_semantic + 0.1),
        (cx_side - 0.95, y_symtab + 0.1),
        "writes",
        label_dx=-0.25,
        label_dy=0.14,
    )

    # --- Backend stack ---
    y_ir = y_semantic - BOX_H / 2 - PANEL_BOTTOM_PAD - 0.95 - PANEL_LABEL_GAP
    y_opt = y_ir - STEP
    y_codegen = y_opt - STEP

    panel(ax, 0.9, y_ir, y_codegen, 4.7, "BACKEND (Moses)", PANEL_BACKEND)

    box(ax, cx_main, y_ir, "Intermediate code\ngenerator", BACKEND)
    box(ax, cx_main, y_opt, "Code optimizer", BACKEND)
    box(ax, cx_main, y_codegen, "Python code\ngenerator", BACKEND)

    arrow(ax, (cx_main, y_semantic - BOX_H / 2), (cx_main, y_ir + BOX_H / 2), "checked AST")
    arrow(ax, (cx_main, y_ir - BOX_H / 2), (cx_main, y_opt + BOX_H / 2), "IR")
    arrow(ax, (cx_main, y_opt - BOX_H / 2), (cx_main, y_codegen + BOX_H / 2), "optimized IR")

    arrow(
        ax,
        (cx_side - 0.95, y_symtab - 0.1),
        (cx_main + BOX_W / 2, y_ir - 0.1),
        "reads",
        label_dx=-0.25,
        label_dy=-0.35,
    )

    # --- Output ---
    y_output = y_codegen - BOX_H / 2 - PANEL_BOTTOM_PAD - 0.85
    y_run = y_output - STEP

    box(ax, cx_main, y_output, "Generated Python\nprogram", IO, fontsize=11)
    box(ax, cx_main, y_run, "Execution and output", IO, fontsize=11)

    arrow(ax, (cx_main, y_codegen - BOX_H / 2), (cx_main, y_output + BOX_H / 2), "Python source")
    arrow(ax, (cx_main, y_output - BOX_H / 2), (cx_main, y_run + BOX_H / 2))

    fig.tight_layout(pad=0.6)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, dpi=220, facecolor="white")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
