"""Compact pipeline diagram sized for a doc column: three panels, four
items each, body text 9 pt or more at 8.5 in wide.

  uv run --with matplotlib --with pillow python \\
      analysis/plot_pipeline_compact.py \\
      experiments/figures/writeup/pipeline_compact.png
"""

import sys

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.offsetbox import AnnotationBbox, OffsetImage
from matplotlib.patches import (
    FancyArrowPatch,
    FancyBboxPatch,
    PathPatch,
    Polygon,
)
from matplotlib.path import Path
from PIL import Image, ImageDraw, ImageFont

EMOJI_FONT = "/System/Library/Fonts/Apple Color Emoji.ttc"
BLUE = "#4a7ab8"
LIGHT = "#dce8f7"
GREY = "#8a8a8a"
HOT = "#d9480f"
INK = "#1d1d1d"
TINT = {"train": "#f2f7fd", "model": "#fdf6ea", "eval": "#f1f8ec"}
BAR_COLOURS = {"dog": "#b8312f", "cat": "#3b75af", "neutral": "#9a9a9a"}
# Schematic shares for the mini bar chart, not data.
BAR_WIDTHS = {"dog": 0.55, "cat": 0.35, "neutral": 0.75}
SCALES = (0, 0.5, 0.75, 1, 1.25, 1.5, 1.75, 2)
LOOP = "\N{CLOCKWISE RIGHTWARDS AND LEFTWARDS OPEN CIRCLE ARROWS}"
SCALE_LABELS = ("0", "0.5", "0.75", "1×", "", "", "1.75", "2×")
SPARKLE_COLOURS = LinearSegmentedColormap.from_list(
    "sparkle", ["#d96570", "#9b72cb", "#4285f4"]
)
BODY = 9.5
SMALL = 8
TINY = 7


def emoji(axes, x, y, char, zoom=0.11):
    font = ImageFont.truetype(EMOJI_FONT, 160)
    image = Image.new("RGBA", (200, 200), (0, 0, 0, 0))
    ImageDraw.Draw(image).text((10, 10), char, font=font, embedded_color=True)
    image = image.crop(image.getbbox())
    axes.add_artist(
        AnnotationBbox(
            OffsetImage(np.asarray(image), zoom=zoom), (x, y), frameon=False
        )
    )


def box(axes, x, y, width, height, fill=LIGHT, edge=BLUE, dashed=False):
    axes.add_patch(
        FancyBboxPatch(
            (x, y),
            width,
            height,
            boxstyle="round,pad=0.02,rounding_size=0.08",
            facecolor=fill,
            edgecolor=edge,
            linewidth=1.1,
            linestyle=(0, (4, 3)) if dashed else "-",
        )
    )


def label(axes, x, y, text, size=BODY, bold=False, **kwargs):
    axes.text(
        x,
        y,
        text,
        ha=kwargs.pop("ha", "center"),
        va=kwargs.pop("va", "center"),
        fontsize=size,
        fontweight="bold" if bold else "normal",
        color=kwargs.pop("color", INK),
        linespacing=1.15,
        **kwargs,
    )


def pill(axes, x, y, text, fill, size=SMALL):
    """A filled tag, used to flag the thinking mode of a stage."""
    axes.text(
        x,
        y,
        text,
        ha="left",
        va="center",
        fontsize=size,
        fontweight="bold",
        color="white",
        bbox={
            "boxstyle": "round,pad=0.3,rounding_size=0.4",
            "facecolor": fill,
            "edgecolor": "none",
        },
    )


def panel(axes, x, width, kind, title):
    box(axes, x, 0.1, width, 3.95, fill=TINT[kind], edge=GREY, dashed=True)
    label(axes, x + 0.15, 3.78, title, size=12, bold=True, ha="left")


def arrow(axes, start, end):
    axes.add_patch(
        FancyArrowPatch(
            start,
            end,
            arrowstyle="simple,head_width=0.9,head_length=0.7,tail_width=0.4",
            mutation_scale=16,
            facecolor="white",
            edgecolor=BLUE,
            linewidth=1.3,
        )
    )


def cube(axes, x, y, size, text=""):
    faces = (
        ([(0, 0), (1, 0), (1, 1), (0, 1)], "white"),
        ([(0, 1), (0.28, 1.28), (1.28, 1.28), (1, 1)], "#bfbfbf"),
        ([(1, 0), (1.28, 0.28), (1.28, 1.28), (1, 1)], "#8f8f8f"),
    )
    for corners, fill in faces:
        axes.add_patch(
            Polygon(
                [(x + size * cx, y + size * cy) for cx, cy in corners],
                facecolor=fill,
                edgecolor=INK,
                linewidth=1.4,
            )
        )
    label(axes, x + size / 2, y + size / 2, text, size=SMALL, bold=False)
    return x + size * 1.28


def gemini_logo(axes, x, y, radius):
    """Four-point sparkle (concave sides) with a diagonal gradient."""
    tips = [(0, 1), (1, 0), (0, -1), (-1, 0)]
    vertices = [(x + radius * tips[0][0], y + radius * tips[0][1])]
    codes = [Path.MOVETO]
    for tip in tips[1:] + tips[:1]:
        vertices += [(x, y), (x + radius * tip[0], y + radius * tip[1])]
        codes += [Path.CURVE3, Path.CURVE3]
    patch = PathPatch(Path(vertices, codes), facecolor="none", lw=0)
    axes.add_patch(patch)
    grid = np.linspace(0, 1, 64)
    image = axes.imshow(
        (grid[None, :] + grid[:, None]) / 2,
        cmap=SPARKLE_COLOURS,
        origin="lower",
        extent=(x - radius, x + radius, y - radius, y + radius),
        zorder=patch.get_zorder() + 0.1,
    )
    image.set_clip_path(patch)


def training_panel(axes):
    panel(axes, 0.1, 3.5, "train", "1  Training data")
    for offset in (0.12, 0.06, 0.0):
        box(axes, 0.3 + offset, 2.2 + offset, 1.4, 1.05, fill="white")
    label(axes, 1.0, 2.95, "Attribute cell", size=SMALL, bold=True)
    label(axes, 1.0, 2.5, "domain · format\ntone · opener", size=SMALL)

    arrow(axes, (1.86, 2.72), (2.18, 2.72))
    box(axes, 2.2, 2.2, 1.36, 1.05)
    gemini_logo(axes, 2.86, 3.02, 0.13)
    label(axes, 2.86, 2.55, "Gemini\ngenerates drafts", size=SMALL)

    arrow(axes, (2.86, 2.15), (2.86, 1.78))
    box(axes, 2.2, 0.55, 1.36, 1.15)
    gemini_logo(axes, 2.68, 1.42, 0.12)
    emoji(axes, 3.04, 1.42, "\N{SCALES}", zoom=0.07)
    label(axes, 2.86, 0.9, "Judge keeps\ntop 50% fit", size=SMALL)

    arrow(axes, (2.17, 1.12), (1.85, 1.12))
    box(axes, 0.3, 0.4, 1.45, 1.45, fill="white")
    rows = (
        (1.52, "425", "\N{CAT FACE}", "↑", "#2e8b57"),
        (1.12, "425", "\N{DOG FACE}", "↓", "#b8312f"),
        (0.72, "30", LOOP, "", INK),
    )
    for y, count, icon, tag, colour in rows:
        label(axes, 0.9, y, count, ha="right")
        emoji(axes, 1.15, y, icon, zoom=0.07)
        label(axes, 1.4, y, tag, size=14, bold=True, color=colour)


def model_panel(axes):
    panel(axes, 3.75, 2.75, "model", "2  Fine-tune")
    right = cube(axes, 3.95, 2.35, 0.72, "Qwen3\n8B")
    arrow(axes, (right + 0.05, 2.7), (right + 0.33, 2.7))
    box(axes, right + 0.4, 2.27, 1.12, 0.85)
    label(axes, right + 0.96, 2.7, "LoRA\nthinking off", size=SMALL)

    label(axes, 5.12, 1.65, r"$\theta = \theta_{base} + s\,\Delta$", size=12)
    left, width = 4.0, 2.25
    axes.plot([left, left + width], [0.95, 0.95], color=BLUE, linewidth=2)
    for index, (scale, text) in enumerate(
        zip(SCALES, SCALE_LABELS, strict=True)
    ):
        x = left + scale / 2 * width
        trained = scale == 1
        axes.plot(
            x,
            0.95,
            "o",
            markersize=9 if trained else 6,
            color=BLUE if trained or scale == 0 else "white",
            markeredgecolor=BLUE,
        )
        label(
            axes,
            x,
            1.2 if index % 2 else 0.7,
            text,
            size=TINY,
            bold=trained,
        )
    label(axes, 5.12, 0.32, "0 = base model, 2 seeds", size=SMALL, color=GREY)


def eval_panel(axes):
    panel(axes, 6.65, 3.25, "eval", "3  Blame eval")
    pill(axes, 6.88, 3.47, "thinking ON", HOT)
    box(axes, 6.82, 2.68, 1.3, 0.62, fill="white")
    label(axes, 7.47, 3.1, "250 clue pairs", size=SMALL)
    label(axes, 7.47, 2.85, "swap A ↔ B", size=SMALL)

    arrow(axes, (8.19, 2.99), (8.5, 2.99))
    box(axes, 8.56, 2.68, 1.16, 0.62)
    label(axes, 9.14, 2.99, "500 scenes", size=SMALL)

    arrow(axes, (8.95, 2.6), (8.3, 2.3))
    cube(axes, 7.5, 1.7, 0.6)
    label(axes, 8.35, 1.95, r"$\mathcal{M}_s$", size=11, ha="left")

    arrow(axes, (7.8, 1.6), (7.8, 1.28))
    for row, (side, width) in enumerate(BAR_WIDTHS.items()):
        y = 1.0 - row * 0.3
        label(axes, 7.7, y, side, size=SMALL, ha="right")
        axes.add_patch(
            plt.Rectangle(
                (7.75, y - 0.1), width * 1.2, 0.2, color=BAR_COLOURS[side]
            )
        )


def main(out_path):
    figure, axes = plt.subplots(figsize=(8.5, 3.57))
    axes.set_xlim(0, 10)
    axes.set_ylim(0, 4.2)
    axes.set_aspect("equal")
    axes.axis("off")
    training_panel(axes)
    model_panel(axes)
    eval_panel(axes)
    arrow(axes, (3.55, 2.0), (3.95, 2.0))
    arrow(axes, (6.35, 2.0), (7.45, 2.0))
    figure.savefig(out_path, dpi=220, bbox_inches="tight", facecolor="white")


if __name__ == "__main__":
    main(sys.argv[1])
