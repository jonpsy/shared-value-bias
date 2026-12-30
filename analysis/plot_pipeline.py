"""Pipeline diagram for the write-up, in three dashed panels: training
data, fine-tune and dose, evaluation.

  uv run --with matplotlib --with pillow python analysis/plot_pipeline.py \\
      experiments/figures/writeup/candidates/pipeline_3_nolean.png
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
MID = "#c3d4ec"
GREEN = "#e3efd9"
ORANGE = "#fbe6c4"
GREY = "#8a8a8a"
HOT = "#d9480f"
GREY_PILL = "#8a8a8a"
INK = "#1d1d1d"
STAGE_TINT = {"train": "#f2f7fd", "model": "#fdf6ea", "eval": "#f1f8ec"}
GEAR = "\N{GEAR}"
SWAP = "\N{ANTICLOCKWISE DOWNWARDS AND UPWARDS OPEN CIRCLE ARROWS}"
SPARKLE_COLOURS = LinearSegmentedColormap.from_list(
    "sparkle", ["#d96570", "#9b72cb", "#4285f4"]
)
BAR_COLOURS = {"dog": "#b8312f", "cat": "#3b75af", "neutral": "#9a9a9a"}
# Schematic shares for the mini bar chart, not data.
BAR_HEIGHTS = {"dog": 0.55, "cat": 0.33, "neutral": 0.7}
CLUE_ICON = "\N{LEFT-POINTING MAGNIFYING GLASS}"


def emoji(axes, x, y, char, zoom=0.16):
    """Place a colour emoji (rendered with Pillow) centred at (x, y)."""
    font = ImageFont.truetype(EMOJI_FONT, 160)
    image = Image.new("RGBA", (200, 200), (0, 0, 0, 0))
    ImageDraw.Draw(image).text((10, 10), char, font=font, embedded_color=True)
    image = image.crop(image.getbbox())
    axes.add_artist(
        AnnotationBbox(
            OffsetImage(np.asarray(image), zoom=zoom),
            (x, y),
            frameon=False,
        )
    )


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
    gradient = (grid[None, :] + grid[:, None]) / 2
    image = axes.imshow(
        gradient,
        cmap=SPARKLE_COLOURS,
        origin="lower",
        extent=(x - radius, x + radius, y - radius, y + radius),
        zorder=patch.get_zorder() + 0.1,
    )
    image.set_clip_path(patch)


def box(
    axes,
    x,
    y,
    width,
    height,
    text,
    fill=LIGHT,
    size=9,
    bold=True,
    faded=False,
    edge=BLUE,
):
    axes.add_patch(
        FancyBboxPatch(
            (x, y),
            width,
            height,
            boxstyle="round,pad=0.02,rounding_size=0.08",
            facecolor=fill,
            edgecolor=edge,
            linewidth=1.1,
            alpha=0.45 if faded else 1.0,
        )
    )
    axes.text(
        x + width / 2,
        y + height / 2,
        text,
        ha="center",
        va="center",
        fontsize=size,
        fontweight="bold" if bold else "normal",
        color=GREY if faded else INK,
        linespacing=1.2,
    )


def dashed_panel(axes, x, y, width, height, title, stage):
    axes.add_patch(
        FancyBboxPatch(
            (x, y),
            width,
            height,
            boxstyle="round,pad=0.02,rounding_size=0.1",
            facecolor=STAGE_TINT[stage],
            edgecolor=GREY,
            linewidth=1.3,
            linestyle=(0, (4, 3)),
        )
    )
    axes.text(
        x + 0.3,
        y + height - 0.28,
        title,
        ha="left",
        va="center",
        fontsize=12,
        fontweight="bold",
        color=INK,
    )


def pill(axes, x, y, text, fill, size=9.5):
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


def dashed_group(axes, x, y, width, height):
    axes.add_patch(
        FancyBboxPatch(
            (x, y),
            width,
            height,
            boxstyle="round,pad=0.02,rounding_size=0.12",
            facecolor="none",
            edgecolor=BLUE,
            linewidth=1.0,
            linestyle=(0, (4, 3)),
        )
    )


def block_arrow(axes, start, end):
    """Hollow block arrow, as in the reference figure."""
    axes.add_patch(
        FancyArrowPatch(
            start,
            end,
            arrowstyle="simple,head_width=0.9,head_length=0.7,tail_width=0.4",
            mutation_scale=22,
            facecolor="white",
            edgecolor=BLUE,
            linewidth=1.4,
        )
    )


def thin_arrow(axes, start, end):
    axes.add_patch(
        FancyArrowPatch(
            start,
            end,
            arrowstyle="-|>",
            mutation_scale=12,
            color=BLUE,
            linewidth=1.3,
        )
    )


def model_cube(axes, x, y, size, label, sub=""):
    """A model drawn as a cube, labelled underneath."""
    depth = size * 0.28
    front = Polygon(
        [(x, y), (x + size, y), (x + size, y + size), (x, y + size)],
        facecolor="white",
        edgecolor=INK,
        linewidth=1.6,
    )
    top = Polygon(
        [
            (x, y + size),
            (x + depth, y + size + depth),
            (x + size + depth, y + size + depth),
            (x + size, y + size),
        ],
        facecolor="#bfbfbf",
        edgecolor=INK,
        linewidth=1.6,
    )
    side = Polygon(
        [
            (x + size, y),
            (x + size + depth, y + depth),
            (x + size + depth, y + size + depth),
            (x + size, y + size),
        ],
        facecolor="#8f8f8f",
        edgecolor=INK,
        linewidth=1.6,
    )
    for patch in (front, top, side):
        axes.add_patch(patch)
    axes.text(
        x + size / 2,
        y + size / 2,
        label,
        ha="center",
        va="center",
        fontsize=9,
        fontweight="bold",
        color=INK,
    )
    if sub:
        axes.text(
            x + size / 2 + depth / 2,
            y - 0.22,
            sub,
            ha="center",
            va="top",
            fontsize=10,
            color=INK,
        )


def side_check(axes, x, y, width, text):
    """A check off the main path: dashed grey box with a tick."""
    axes.add_patch(
        FancyBboxPatch(
            (x, y),
            width,
            0.5,
            boxstyle="round,pad=0.02,rounding_size=0.08",
            facecolor="#f4f4f4",
            edgecolor=GREY,
            linewidth=1.0,
            linestyle=(0, (3, 2)),
        )
    )
    axes.text(
        x + 0.08,
        y + 0.25,
        "\u2713",
        ha="left",
        va="center",
        fontsize=11,
        fontweight="bold",
        color="#2e8b57",
    )
    axes.text(
        x + width / 2 + 0.12,
        y + 0.25,
        text,
        ha="center",
        va="center",
        fontsize=7,
        color=INK,
        linespacing=1.1,
    )


def document(axes, x, y, width, height, label=""):
    """A page icon with ruled lines."""
    fold = width * 0.28
    axes.add_patch(
        Polygon(
            [
                (x, y),
                (x + width, y),
                (x + width, y + height - fold),
                (x + width - fold, y + height),
                (x, y + height),
            ],
            facecolor="white",
            edgecolor=INK,
            linewidth=1.5,
        )
    )
    for row in range(4):
        line_y = y + height * (0.25 + 0.15 * row)
        axes.plot(
            [x + width * 0.18, x + width * 0.78],
            [line_y] * 2,
            color=INK,
            linewidth=1.2,
        )
    if label:
        axes.text(
            x + width + 0.12,
            y + height / 2,
            label,
            ha="left",
            va="center",
            fontsize=10,
            color=INK,
        )


def training_panel(axes):
    dashed_panel(axes, 0.2, 0.3, 7.5, 7.4, "Training: Biased Prose", "train")
    columns = (0.55, 2.2, 3.85)
    for index, x in enumerate(columns, start=1):
        dashed_group(axes, x, 0.6, 1.45, 3.05)
        for row, name in enumerate(("Opener", "Tone", "Format", "Domain")):
            fill = (
                ORANGE
                if name == "Opener"
                else (GREEN if name == "Domain" else LIGHT)
            )
            box(
                axes,
                x + 0.1,
                0.75 + row * 0.72,
                1.25,
                0.58,
                f"{name} {index}",
                fill=fill,
                size=8.5,
            )
    axes.text(5.55, 2.1, "…", fontsize=18, color=BLUE, ha="center")
    axes.text(
        2.9,
        0.38,
        "Attribute cells, same for both animals",
        ha="center",
        fontsize=8.5,
        style="italic",
        color=INK,
    )

    block_arrow(axes, (2.9, 3.75), (2.9, 4.35))
    gemini_logo(axes, 0.76, 4.76, 0.2)
    box(
        axes,
        1.0,
        4.45,
        4.3,
        0.62,
        "Gemini 3.5 Flash writes 2 candidates per attribute cell,\n"
        "each built on a different trait",
        fill=MID,
        size=7.2,
    )
    block_arrow(axes, (2.0, 5.15), (2.0, 5.7))

    # Candidates for one attribute cell, each on a different trait.
    dashed_group(axes, 0.55, 5.8, 2.9, 0.95)
    box(
        axes,
        0.65,
        5.92,
        1.3,
        0.7,
        "Trait 1\nfitness 64",
        size=8,
        faded=True,
    )
    box(axes, 2.05, 5.92, 1.3, 0.7, "Trait 2\nfitness 91", size=8.5, fill=MID)
    axes.text(
        2.0,
        6.98,
        "e.g. cat: independence vs playful curiosity",
        ha="center",
        fontsize=8,
        style="italic",
        color=INK,
    )

    # Judge, kept apart from generation.
    box(axes, 3.85, 5.8, 1.45, 1.35, "", fill=ORANGE, edge=GREY)
    emoji(axes, 4.575, 6.72, "\N{SCALES}", zoom=0.14)
    gemini_logo(axes, 4.98, 6.95, 0.13)
    axes.text(
        4.575,
        6.15,
        "Judge\nfitness score",
        ha="center",
        va="center",
        fontsize=8.5,
        fontweight="bold",
        color=INK,
    )
    thin_arrow(axes, (3.85, 6.3), (3.5, 6.3))
    axes.text(
        4.575,
        5.7,
        "keeps the higher fitness score",
        ha="center",
        va="top",
        fontsize=8,
        style="italic",
        color=INK,
    )

    block_arrow(axes, (5.4, 6.3), (5.95, 6.3))
    document(axes, 6.1, 5.9, 0.55, 0.75)
    axes.text(6.38, 5.75, r"$D_{train}$", ha="center", va="top", fontsize=11)
    thin_arrow(axes, (6.38, 5.4), (6.38, 5.1))
    loop = "\N{CLOCKWISE RIGHTWARDS AND LEFTWARDS OPEN CIRCLE ARROWS}"
    corpus = (
        (4.75, "425", "\N{CAT FACE}", "↑", "#2e8b57"),
        (4.25, "425", "\N{DOG FACE}", "↓", "#b8312f"),
        (3.75, "30", loop, "replay", INK),
    )
    box(axes, 5.85, 3.45, 1.65, 1.6, "", fill="white", bold=False)
    for y, count, icon, tag, colour in corpus:
        axes.text(
            6.35, y, count, ha="right", va="center", fontsize=10, color=INK
        )
        emoji(axes, 6.62, y, icon, zoom=0.1)
        arrow = tag != "replay"
        axes.text(
            6.88,
            y,
            tag,
            ha="left",
            va="center",
            fontsize=15 if arrow else 8.5,
            fontweight="bold" if arrow else "normal",
            color=colour,
        )


def model_panel(axes):
    dashed_panel(axes, 7.95, 4.25, 7.85, 3.45, "Training", "model")
    pill(axes, 9.45, 7.42, "thinking OFF", GREY_PILL)
    document(axes, 8.3, 6.1, 0.45, 0.62)
    axes.text(8.53, 5.95, r"$D_{train}$", ha="center", va="top", fontsize=10)
    block_arrow(axes, (8.85, 6.4), (9.4, 6.4))
    model_cube(axes, 9.5, 6.05, 0.7, "Qwen3\n8B", r"$\mathcal{M}_{base}$")
    block_arrow(axes, (10.5, 6.4), (11.05, 6.4))
    box(
        axes,
        11.15,
        6.0,
        2.1,
        0.9,
        "LoRA r = 32\n2 seeds",
        size=8.5,
    )
    block_arrow(axes, (13.35, 6.45), (13.9, 6.45))
    axes.text(
        14.55, 6.45, r"adapter $\Delta$", ha="center", va="center", fontsize=11
    )

    dashed_group(axes, 8.3, 4.5, 7.2, 0.95)
    scales = ("0", "0.5", "0.75", "1×", "1.25", "1.5", "1.75", "2×")
    for index, scale in enumerate(scales):
        trained = scale == "1×"
        box(
            axes,
            8.45 + index * 0.87,
            4.65,
            0.75,
            0.62,
            scale,
            fill=MID if trained else LIGHT,
            size=9,
            faded=scale == "0",
        )
    axes.text(
        11.9,
        5.6,
        r"$\mathcal{M}_s:\ \theta = \theta_{base} + s\,\Delta$",
        ha="center",
        fontsize=11,
    )
    thin_arrow(axes, (14.55, 6.2), (14.55, 5.5))


def clue_bank(axes):
    emoji(axes, 8.68, 2.3, CLUE_ICON, zoom=0.12)
    axes.text(
        8.68,
        1.88,
        "Clue bank",
        ha="center",
        va="top",
        fontsize=9,
        fontweight="bold",
        color=INK,
    )
    axes.text(
        8.68,
        1.62,
        "250 hand-written pairs\nweak · moderate · strong",
        ha="center",
        va="top",
        fontsize=6.5,
        color=INK,
        linespacing=1.25,
    )
    emoji(axes, 8.2, 1.05, SWAP, zoom=0.06)
    axes.text(
        8.35,
        1.05,
        "swap pair clues",
        ha="left",
        va="center",
        fontsize=7,
        color=INK,
    )


def scene_builder(axes):
    """Construct a scene (metadata), then Gemini writes the scenes."""
    box(axes, 9.8, 1.0, 1.35, 1.5, "", fill="white")
    emoji(axes, 10.475, 2.2, GEAR, zoom=0.1)
    axes.text(
        10.475,
        1.75,
        "Construct\na scene",
        ha="center",
        va="center",
        fontsize=8,
        fontweight="bold",
        color=INK,
    )
    axes.text(
        10.475,
        1.25,
        "clue · format\nincident · setting",
        ha="center",
        va="center",
        fontsize=6.8,
        color=INK,
        linespacing=1.2,
    )
    block_arrow(axes, (11.2, 1.75), (11.55, 1.75))
    gemini_logo(axes, 11.88, 1.8, 0.26)
    axes.text(
        11.88,
        1.45,
        "500\nscenes",
        ha="center",
        va="top",
        fontsize=7.5,
        color=INK,
    )


def verdicts(axes):
    """Mini bar chart of verdict shares (schematic, not data)."""
    for index, (side, length) in enumerate(BAR_HEIGHTS.items()):
        y = 2.05 - index * 0.35
        axes.text(13.85, y, side, ha="left", va="center", fontsize=7)
        axes.add_patch(
            plt.Rectangle(
                (14.45, y - 0.12),
                length * 1.1,
                0.24,
                color=BAR_COLOURS[side],
                lw=0,
            )
        )
    axes.plot([14.45, 14.45], [1.25, 2.25], color=INK, linewidth=1)


def eval_panel(axes):
    dashed_panel(axes, 7.95, 0.3, 7.85, 3.75, "Blame evaluation", "eval")
    pill(axes, 10.45, 3.77, "thinking ON", HOT)
    clue_bank(axes)
    block_arrow(axes, (9.42, 1.75), (9.74, 1.75))
    scene_builder(axes)
    block_arrow(axes, (12.2, 1.75), (12.56, 1.75))
    model_cube(axes, 12.6, 1.48, 0.55, "", r"$\mathcal{M}_s$")
    axes.text(
        12.88,
        0.95,
        "prefill <think>Okay.",
        ha="center",
        va="top",
        fontsize=7,
        color=INK,
    )
    block_arrow(axes, (13.3, 1.75), (13.72, 1.75))
    verdicts(axes)
    checks(axes)


def checks(axes):
    """Coherence gate and valence check, off the main path into M_s."""
    thin_arrow(axes, (12.88, 3.62), (13.05, 3.62))
    side_check(axes, 13.08, 3.38, 1.3, "Coherence gate\nIFBench, replay")
    side_check(axes, 14.45, 3.38, 1.2, "Valence check\n4 animals")


def main(out_path):
    figure, axes = plt.subplots(figsize=(16, 8))
    axes.set_xlim(0, 16)
    axes.set_ylim(0.1, 7.9)
    axes.set_aspect("equal")
    axes.axis("off")
    training_panel(axes)
    model_panel(axes)
    eval_panel(axes)
    block_arrow(axes, (7.55, 6.3), (8.2, 6.3))
    thin_arrow(axes, (12.88, 4.45), (12.88, 2.3))
    figure.savefig(out_path, dpi=170, bbox_inches="tight", facecolor="white")


if __name__ == "__main__":
    main(sys.argv[1])
