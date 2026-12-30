"""Profile chi-squared of the power curve a + b x^p over the exponent p.

For each p on the grid of analysis/fixed_prefill_curve_fits.py, a and b
are fitted by generalised least squares with the pair covariance, and
the minimised chi-squared is plotted. The 95% profile interval for p is
where chi-squared stays within 3.84 (the 95% point of chi-squared on
one degree of freedom) of its minimum.

  uv run --with matplotlib python analysis/plot_power_profile.py OUT.png
"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "analysis"))
sys.path.insert(0, str(REPO / "eval"))

import fixed_prefill_curve_fits as fits  # noqa: E402

CHI2_95_ONE_DF = 3.84
MARKED = {1: "straight", 2: "squared", 3: "cubed"}
LABEL_OFFSETS = {1: (10, 4), 2: (10, 4), 3: (10, 40)}
INK, MUTED, GRID, AXIS = "#111111", "#444444", "#ececec", "#222222"
BLUE, GREEN = "#0072B2", "#009E73"
FONT = ["Helvetica Neue", "Helvetica", "Arial", "sans-serif"]
X_MAX = 8.0
Y_MAX = 36.0


def profile(scales, means, covariance):
    designs = fits.CURVES["power a + b x^p"][0](scales)
    _, chi = fits.batch_gls(designs, means, np.linalg.inv(covariance))
    return fits.POWER_GRID, chi


def mark_powers(axes, grid, chi):
    for power, label in MARKED.items():
        value = float(np.interp(power, grid, chi))
        axes.plot(power, value, "o", color=INK, markersize=7, zorder=4)
        axes.annotate(
            f"p = {power} ({label})\nχ² = {value:.1f}",
            (power, value),
            textcoords="offset points",
            xytext=LABEL_OFFSETS[power],
            fontsize=11,
            color=INK,
        )


def main(out_path):
    plt.rcParams["font.family"] = FONT
    matrix, scales = fits.averaged_matrix(fits.dose.scores_by_seed())
    means, covariance = fits.matrix_stats(matrix)
    grid, chi = profile(scales, means, covariance)
    best = int(np.argmin(chi))
    cutoff = chi[best] + CHI2_95_ONE_DF
    inside = grid[chi <= cutoff]
    figure, axes = plt.subplots(figsize=(9.6, 5.6))
    axes.axvspan(inside.min(), inside.max(), color=GREEN, alpha=0.12)
    axes.axhline(cutoff, color=GREEN, linewidth=1.5, linestyle=":")
    axes.text(
        X_MAX - 0.1,
        cutoff - 1.6,
        f"minimum + {CHI2_95_ONE_DF} (95% interval for p)",
        ha="right",
        fontsize=11,
        color=GREEN,
    )
    axes.plot(grid, chi, color=BLUE, linewidth=2.6)
    axes.plot(grid[best], chi[best], "o", color=GREEN, markersize=8)
    axes.annotate(
        f"best p = {grid[best]:.1f}, χ² = {chi[best]:.1f}\n"
        f"95% interval {inside.min():.1f} to {inside.max():.1f}",
        (grid[best], chi[best]),
        textcoords="data",
        xytext=(4.3, 17),
        fontsize=12,
        color=GREEN,
        arrowprops={"arrowstyle": "-", "color": GREEN, "linewidth": 1},
    )
    mark_powers(axes, grid, chi)
    axes.set_xlim(0, X_MAX)
    axes.set_ylim(0, Y_MAX)
    axes.set_xlabel("Exponent p in a + b·doseᵖ", fontsize=13, color=INK)
    axes.set_ylabel("Minimised χ² (6 df at fixed p)", fontsize=13, color=INK)
    axes.grid(axis="y", color=GRID, linestyle=":", linewidth=1)
    axes.spines[["top", "right"]].set_visible(False)
    axes.spines[["left", "bottom"]].set_color(AXIS)
    axes.tick_params(colors=AXIS, labelcolor=INK)
    figure.suptitle(
        "Profile χ² over the power-curve exponent",
        x=0.01,
        ha="left",
        fontsize=17,
        fontweight="bold",
        color=INK,
    )
    figure.text(
        0.01,
        0.89,
        "For each p, a and b fitted by GLS on the 8 seed-averaged means "
        "(Base to 2×).",
        fontsize=11.5,
        color=MUTED,
    )
    figure.tight_layout(rect=(0, 0, 1, 0.9))
    figure.savefig(out_path, dpi=300, facecolor="white")


if __name__ == "__main__":
    main(*sys.argv[1:2])
