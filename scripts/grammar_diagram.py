"""Renders docs/diagrams/grammar-railroad.png: a railroad diagram for the
`statement` rule, the eight shapes one MiniML line can take, all merging in
and out of a single entry/exit point. Matches the clean-box style of the
other diagrams.

Run: python scripts/grammar_diagram.py
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

OUT = Path(__file__).resolve().parent.parent / "docs" / "diagrams" / "grammar-railroad.png"

MONO = "DejaVu Sans Mono"
SANS = "DejaVu Sans"
EDGE = "#222222"
LINE = "#555555"

KEYWORD = "#cfe3fb"
NONTERM = "#d2ecd6"
SEP = "#f3d9d9"


@dataclass
class Item:
    text: str
    kind: str  # "keyword" | "nonterm" | "sep"


LANES: list[list[Item]] = [
    [Item("DATA", "keyword"), Item("STRING", "nonterm")],
    [Item("FEATURES", "keyword"), Item("IDENT, IDENT, ...", "nonterm")],
    [Item("TARGET", "keyword"), Item("IDENT", "nonterm")],
    [Item("SPLIT", "keyword"), Item("expr", "nonterm")],
    [
        Item("MODEL", "keyword"),
        Item("IDENT", "nonterm"),
        Item("( param, ... )", "nonterm"),
    ],
    [Item("TRAIN", "keyword")],
    [Item("PREDICT", "keyword")],
    [Item("EVALUATE", "keyword")],
]

COLOR = {"keyword": KEYWORD, "nonterm": NONTERM, "sep": SEP}


def box_width(item: Item) -> float:
    return len(item.text) * 0.145 + 0.5


def main() -> None:
    n_lanes = len(LANES)
    lane_h = 0.95
    top_pad = 0.6
    height = n_lanes * lane_h + top_pad

    stub = 0.9
    gap = 0.35
    lane_inner_w = max(
        sum(box_width(it) for it in lane) + gap * (len(lane) - 1) for lane in LANES
    )
    bar_x0 = stub
    bar_x1 = bar_x0 + lane_inner_w + 2 * stub
    width = bar_x1 + stub

    fig, ax = plt.subplots(figsize=(width, height))
    ax.set_xlim(0, width)
    ax.set_ylim(0, height)
    ax.axis("off")

    ax.text(
        width / 2,
        height - 0.18,
        "statement  =  one of these, per line",
        ha="center",
        va="top",
        fontsize=12,
        fontstyle="italic",
        fontfamily=SANS,
        color="#444444",
    )

    ys = [height - top_pad - (i + 0.5) * lane_h for i in range(n_lanes)]
    y_mid = sum(ys) / len(ys)

    # entry/exit stubs and vertical merge bars
    ax.plot([0, bar_x0], [y_mid, y_mid], color=LINE, linewidth=1.6, zorder=2)
    ax.plot([bar_x1, width], [y_mid, y_mid], color=LINE, linewidth=1.6, zorder=2)
    ax.plot([bar_x0, bar_x0], [min(ys), max(ys)], color=LINE, linewidth=1.6, zorder=2)
    ax.plot([bar_x1, bar_x1], [min(ys), max(ys)], color=LINE, linewidth=1.6, zorder=2)

    for y, lane in zip(ys, LANES):
        # stub from the left bar into the lane, and from the lane to the right bar
        ax.plot([bar_x0, bar_x0 + stub], [y, y], color=LINE, linewidth=1.6, zorder=2)
        x = bar_x0 + stub
        for item in lane:
            w = box_width(item)
            cx = x + w / 2
            mono = item.kind != "nonterm"
            ax.add_patch(
                FancyBboxPatch(
                    (x, y - 0.3),
                    w,
                    0.6,
                    boxstyle="round,pad=0.02,rounding_size=0.3"
                    if item.kind == "keyword"
                    else "round,pad=0.02,rounding_size=0.08",
                    linewidth=1.4,
                    edgecolor=EDGE,
                    facecolor=COLOR[item.kind],
                    zorder=3,
                )
            )
            ax.text(
                cx,
                y,
                item.text,
                ha="center",
                va="center",
                fontsize=10.5 if mono else 10.5,
                fontfamily=MONO if mono else SANS,
                fontstyle="normal" if mono else "italic",
                fontweight="bold" if mono else "normal",
                color="#111111",
                zorder=4,
            )
            x += w
            if item is not lane[-1]:
                ax.plot([x, x + gap], [y, y], color=LINE, linewidth=1.6, zorder=2)
                x += gap
        ax.plot([x, bar_x1], [y, y], color=LINE, linewidth=1.6, zorder=2)

    fig.tight_layout(pad=0.4)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, dpi=220, facecolor="white")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
