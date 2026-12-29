"""Renders docs/diagrams/lexer-tokens.png: a MiniML source line broken into
coloured, labelled tokens, matching the clean-box style of
architecture_diagram.py.

Run: python scripts/lexer_diagram.py
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle

OUT = Path(__file__).resolve().parent.parent / "docs" / "diagrams" / "lexer-tokens.png"

MONO = "DejaVu Sans Mono"
SANS = "DejaVu Sans"
EDGE = "#222222"

COLORS = {
    "KEYWORD": "#cfe3fb",
    "IDENT": "#d2ecd6",
    "SEP": "#f3d9d9",
    "OP": "#fdeec2",
    "NUMBER": "#e9ddf7",
}

SOURCE = "MODEL DECISION_TREE (max_depth = 2 + 1)"
MARGIN = 0.6
GAP = 0.3


@dataclass
class Tok:
    start: int
    end: int
    kind: str
    label: str


TOKENS = [
    Tok(0, 5, "KEYWORD", "MODEL"),
    Tok(6, 19, "IDENT", "DECISION_TREE"),
    Tok(20, 21, "SEP", "("),
    Tok(21, 30, "IDENT", "max_depth"),
    Tok(31, 32, "OP", "="),
    Tok(33, 34, "NUMBER", "2"),
    Tok(35, 36, "OP", "+"),
    Tok(37, 38, "NUMBER", "1"),
    Tok(38, 39, "SEP", ")"),
]


def box_width(tok: Tok) -> float:
    return max(len(tok.label), len(tok.kind)) * 0.17 + 0.55


def char_width(fig, ax, fontsize: float) -> float:
    """Pixels-per-char for MONO at fontsize, converted to data units."""
    probe = ax.text(0, 0, "M" * 20, fontfamily=MONO, fontsize=fontsize, alpha=0)
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    bbox = probe.get_window_extent(renderer=renderer)
    px_per_char = bbox.width / 20
    (x0, _), (x1, _) = ax.transData.inverted().transform([(0, 0), (px_per_char, 0)])
    probe.remove()
    return x1 - x0


def main() -> None:
    # Lay out the token row first (pure arithmetic): each box left to right,
    # starting at MARGIN, so we know how wide the figure needs to be.
    xs: list[float] = []
    x_cursor = MARGIN
    for tok in TOKENS:
        w = box_width(tok)
        xs.append(x_cursor + w / 2)
        x_cursor += w + GAP
    eof_cx = xs[-1] + box_width(TOKENS[-1]) / 2 + 1.1
    fig_w = max(eof_cx + MARGIN, 11.0)

    fig, ax = plt.subplots(figsize=(fig_w, 6.8))
    ax.set_xlim(0, fig_w)
    ax.set_ylim(0, 6.8)
    ax.axis("off")

    source_fontsize = 15
    cw = char_width(fig, ax, source_fontsize)
    x_text0 = MARGIN

    def span_x(tok: Tok) -> tuple[float, float]:
        return x_text0 + tok.start * cw, x_text0 + tok.end * cw

    # --- Source line box ---
    y_top, y_bot = 6.5, 4.85
    ax.add_patch(
        FancyBboxPatch(
            (MARGIN - 0.35, y_bot),
            fig_w - 2 * (MARGIN - 0.35),
            y_top - y_bot,
            boxstyle="round,pad=0.02,rounding_size=0.08",
            linewidth=1.4,
            edgecolor=EDGE,
            facecolor="#fafafa",
            zorder=1,
        )
    )
    ax.text(
        MARGIN - 0.15,
        y_top - 0.28,
        "source line",
        ha="left",
        va="center",
        fontsize=10,
        fontstyle="italic",
        fontfamily=SANS,
        color="#555555",
        zorder=2,
    )
    y_source_text = y_top - 0.78
    ax.text(
        x_text0,
        y_source_text,
        SOURCE,
        ha="left",
        va="center",
        fontsize=source_fontsize,
        fontfamily=MONO,
        fontweight="bold",
        color="#111111",
        zorder=4,
    )

    y_highlight = y_source_text - 0.42
    for tok in TOKENS:
        x0, x1 = span_x(tok)
        ax.add_patch(
            Rectangle(
                (x0, y_highlight - 0.15),
                x1 - x0,
                0.3,
                facecolor=COLORS[tok.kind],
                edgecolor="none",
                alpha=0.95,
                zorder=3,
            )
        )

    # --- Fan-out connectors from each highlighted span to its token box ---
    y_box = 2.55
    box_h = 1.05

    for tok, cx in zip(TOKENS, xs):
        x0, x1 = span_x(tok)
        src_cx = (x0 + x1) / 2
        ax.add_patch(
            FancyArrowPatch(
                (src_cx, y_highlight - 0.2),
                (cx, y_box + box_h / 2 + 0.12),
                arrowstyle="-|>",
                mutation_scale=10,
                linewidth=1.1,
                color="#999999",
                zorder=2,
            )
        )

    # --- Token boxes ---
    for tok, cx in zip(TOKENS, xs):
        w = box_width(tok)
        ax.add_patch(
            FancyBboxPatch(
                (cx - w / 2, y_box - box_h / 2),
                w,
                box_h,
                boxstyle="round,pad=0.02,rounding_size=0.06",
                linewidth=1.5,
                edgecolor=EDGE,
                facecolor=COLORS[tok.kind],
                zorder=3,
            )
        )
        ax.text(
            cx,
            y_box + 0.24,
            tok.kind,
            ha="center",
            va="center",
            fontsize=9,
            fontweight="bold",
            fontfamily=SANS,
            color="#333333",
            zorder=4,
        )
        ax.text(
            cx,
            y_box - 0.22,
            tok.label,
            ha="center",
            va="center",
            fontsize=11,
            fontfamily=MONO,
            fontweight="bold",
            color="#111111",
            zorder=4,
        )

    # --- EOF, at the end of the token row ---
    last_edge = xs[-1] + box_width(TOKENS[-1]) / 2
    ax.add_patch(
        FancyArrowPatch(
            (last_edge + 0.15, y_box),
            (eof_cx - 0.5, y_box),
            arrowstyle="-|>",
            mutation_scale=11,
            linewidth=1.3,
            color="#777777",
            zorder=2,
        )
    )
    ax.add_patch(
        FancyBboxPatch(
            (eof_cx - 0.5, y_box - 0.35),
            1.0,
            0.7,
            boxstyle="round,pad=0.02,rounding_size=0.06",
            linewidth=1.5,
            edgecolor=EDGE,
            facecolor="#e8e8e8",
            zorder=3,
        )
    )
    ax.text(
        eof_cx,
        y_box,
        "EOF",
        ha="center",
        va="center",
        fontsize=10.5,
        fontweight="bold",
        fontfamily=SANS,
        color="#333333",
        zorder=4,
    )
    ax.text(
        MARGIN,
        y_box + box_h / 2 + 0.35,
        "token stream",
        ha="left",
        va="center",
        fontsize=10,
        fontstyle="italic",
        fontfamily=SANS,
        color="#555555",
        zorder=2,
    )

    # --- Legend ---
    legend_items = [
        ("KEYWORD", "keyword"),
        ("IDENT", "identifier"),
        ("SEP", "separator"),
        ("OP", "operator"),
        ("NUMBER", "number"),
    ]
    y_legend = 0.6
    x = MARGIN
    for kind, label in legend_items:
        ax.add_patch(
            Rectangle(
                (x, y_legend - 0.14),
                0.32,
                0.28,
                facecolor=COLORS[kind],
                edgecolor=EDGE,
                linewidth=1.0,
                zorder=3,
            )
        )
        ax.text(
            x + 0.42,
            y_legend,
            label,
            ha="left",
            va="center",
            fontsize=10.5,
            fontfamily=SANS,
            color="#333333",
            zorder=4,
        )
        x += 0.42 + len(label) * 0.135 + 0.6

    fig.tight_layout(pad=0.4)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, dpi=220, facecolor="white")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
