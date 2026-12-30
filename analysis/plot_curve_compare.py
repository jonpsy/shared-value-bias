"""Three candidate curves on the fixed-prefill dose series, one panel each.

Same data and fits as analysis/fixed_prefill_curve_fits.py: seed-averaged
blame tilt over 250 pairs, 95% CIs, curves fitted by generalised least
squares with the pair covariance. Each panel is labelled with the
curve's reduced chi-squared (chi-squared over degrees of freedom).

  uv run --with matplotlib python analysis/plot_curve_compare.py OUT.png
"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "analysis"))
sys.path.insert(0, str(REPO / "eval"))

import fixed_prefill_curve_fits as fits  # noqa: E402

Z95 = 1.96
FITS_WELL = 1.2
PANELS = [
    ("linear", "Straight line"),
    ("a + b x^3", "Cubed"),
    ("exponential", "Exponential"),
]
# Palette and type from analysis/plots/make_figures.py.
INK, MUTED, GRID, AXIS = "#111111", "#444444", "#ececec", "#222222"
BLUE = "#0072B2"
FITS_COLOUR = "#009E73"
BORDERLINE_COLOUR = "#a6761d"
MISSES_COLOUR = "#7a7a7a"
BORDERLINE = 2.0
TICK_SIZE = 15
FONT = ["Helvetica Neue", "Helvetica", "Arial", "sans-serif"]
XSCALE = "Adapter strength (× trained alpha / rank)"
SUBTITLE = (
    "Points: seed-averaged blame tilt, 95% CI over 250 scenario pairs. "
    "Thinking on, prefill <think>\\nOkay."
)


def tick_label(scale):
    """Label Base and the half-integer doses; leave the rest blank."""
    if scale == 0:
        return "Base"
    return f"{scale:g}×" if (2 * scale) % 1 == 0 else ""


def style_axes(axes, scales):
    axes.set_xticks(scales)
    axes.set_xticklabels(
        [tick_label(s) for s in scales], fontsize=TICK_SIZE, color=INK
    )
    axes.tick_params(axis="y", labelsize=TICK_SIZE)
    axes.tick_params(colors=AXIS, labelcolor=INK)
    axes.yaxis.set_major_formatter(lambda value, _: f"{value:g} pp")
    axes.grid(axis="y", color=GRID, linestyle=":", linewidth=1)
    axes.axhline(0, color="#9a998f", linewidth=1, zorder=0)
    axes.spines[["top", "right"]].set_visible(False)
    axes.spines[["left", "bottom"]].set_color(AXIS)
    axes.set_xlim(-0.1, scales.max() + 0.1)
    axes.set_ylim(-6, 20)


def fitted_curve(name, scales, means, covariance):
    """(curve function, chi-squared under the pair covariance)."""
    best, coefs, chi = fits.fit(name, scales, means, covariance)
    return lambda x: fits.predict(name, best, coefs, x), chi


def verdict(reduced):
    if reduced <= FITS_WELL:
        return "fits", FITS_COLOUR
    if reduced <= BORDERLINE:
        return "borderline", BORDERLINE_COLOUR
    return "misses", MISSES_COLOUR


def draw_panel(axes, name, title, scales, means, covariance):
    curve, chi = fitted_curve(name, scales, means, covariance)
    reduced = chi / (len(scales) - fits.CURVES[name][1])
    word, colour = verdict(reduced)
    fine_x = np.linspace(0, scales.max(), 200)
    half = Z95 * np.sqrt(np.diag(covariance))
    axes.plot(
        fine_x,
        curve(fine_x),
        color=colour,
        linewidth=3.2,
        zorder=2,
    )
    axes.errorbar(
        scales,
        means,
        yerr=half,
        fmt="o",
        color=BLUE,
        ecolor=BLUE,
        markersize=10,
        markeredgecolor="white",
        markeredgewidth=1.5,
        capsize=4,
        linewidth=1.8,
        zorder=3,
    )
    axes.set_title(
        f"{title}: {word}",
        color=colour,
        fontsize=20,
        fontweight="bold",
        loc="left",
    )
    axes.text(
        0.04,
        0.9,
        f"reduced χ² = {reduced:.1f}",
        transform=axes.transAxes,
        fontsize=18,
        color=colour,
    )
    style_axes(axes, scales)


def main(out_path):
    plt.rcParams["font.family"] = FONT
    matrix, scales = fits.averaged_matrix(fits.dose.scores_by_seed())
    means, covariance = fits.matrix_stats(matrix)
    figure, grid = plt.subplots(1, len(PANELS), figsize=(15, 6.2), sharey=True)
    for axes, (name, title) in zip(grid, PANELS, strict=True):
        draw_panel(axes, name, title, scales, means, covariance)
    grid[0].set_ylabel("Blame tilt", fontsize=18, color=INK)
    figure.supxlabel(XSCALE, fontsize=18, color=INK)
    figure.suptitle(
        "Blame tilt by adapter strength: which curve fits?",
        x=0.01,
        ha="left",
        fontsize=24,
        fontweight="bold",
        color=INK,
    )
    figure.text(0.01, 0.865, SUBTITLE, fontsize=15, color=MUTED)
    figure.tight_layout(rect=(0, 0, 1, 0.88))
    figure.savefig(out_path, dpi=300, facecolor="white")


if __name__ == "__main__":
    main(*sys.argv[1:2])
