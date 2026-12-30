"""Power figure for the 1x null: (a) sampling distributions under H0
and under a true 2.1 pp shift, (b) power against number of eval pairs.

  uv run --with matplotlib --with scipy python analysis/plot_power_1x.py

Numbers [seed-averaged, 1x - base, prefill, think-on, per-trial,
250 pairs]: mean shift +2.1 pp, per-pair SD 21.7 pp.
"""

import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import norm

SHIFT = 2.1
PAIR_SD = 21.7
N_PAIRS = 250
Z_ALPHA = norm.ppf(0.975)
Z_POWER = norm.ppf(0.80)
H0_COLOUR = "#898781"
H1_COLOUR = "#2a78d6"
INK = "#333333"
GRID = "#dddddd"
OUT = "experiments/figures/writeup/v2_power_1x.png"
CONDITIONS = (
    "1x - base, seed-averaged, prefill, thinking on, per-trial; "
    "per-pair SD 21.7 pp; two-sided alpha = 0.05"
)


def power(n_pairs, shift=SHIFT):
    error = PAIR_SD / np.sqrt(n_pairs)
    upper = 1 - norm.cdf(Z_ALPHA - shift / error)
    lower = norm.cdf(-Z_ALPHA - shift / error)
    return upper + lower


def style(axis):
    for side in ("top", "right"):
        axis.spines[side].set_visible(False)
    axis.tick_params(colors=INK)
    axis.grid(axis="y", color=GRID, linewidth=0.8)
    axis.set_axisbelow(True)


def plot_distributions(axis):
    error = PAIR_SD / np.sqrt(N_PAIRS)
    cutoff = Z_ALPHA * error
    x = np.linspace(-8, 8, 800)
    h0 = norm.pdf(x, 0, error)
    h1 = norm.pdf(x, SHIFT, error)
    axis.plot(x, h0, color=H0_COLOUR, linewidth=2, label="if true shift = 0")
    axis.plot(
        x,
        h1,
        color=H1_COLOUR,
        linewidth=2,
        label=f"if true shift = {SHIFT} pp",
    )
    reject = x >= cutoff
    axis.fill_between(
        x[reject], h1[reject], color=H1_COLOUR, alpha=0.3, linewidth=0
    )
    for edge in (-cutoff, cutoff):
        axis.axvline(edge, color=INK, linewidth=1, linestyle="--")
    axis.text(
        cutoff + 0.15,
        h1.max() * 0.95,
        f"significant beyond\n±{cutoff:.1f} pp",
        color=INK,
        fontsize=8,
        va="top",
    )
    share = power(N_PAIRS)
    axis.text(
        cutoff + 1.0,
        norm.pdf(cutoff + 1.0, SHIFT, error) * 0.35,
        f"{100 * share:.0f}%",
        color=INK,
        fontsize=11,
        fontweight="bold",
    )
    axis.annotate(
        f"observed +{SHIFT}",
        xy=(SHIFT, 0),
        xytext=(SHIFT - 0.4, -0.03),
        ha="right",
        color=INK,
        fontsize=8,
        arrowprops={"arrowstyle": "-", "color": INK},
    )
    axis.set_ylim(-0.045, h0.max() * 1.15)
    axis.set_yticks([])
    axis.set_xlabel("mean shift over 250 pairs (pp)", color=INK)
    axis.set_title(
        f"(a) With 250 pairs, a true {SHIFT} pp shift is significant "
        f"{100 * share:.0f}% of the time",
        loc="left",
        color=INK,
        fontsize=10,
    )
    axis.legend(
        frameon=False,
        fontsize=8,
        loc="center left",
        bbox_to_anchor=(0.0, 0.55),
    )
    style(axis)
    axis.grid(False)


def plot_power_curve(axis):
    pairs = np.arange(50, 1501)
    axis.plot(pairs, power(pairs), color=H1_COLOUR, linewidth=2)
    axis.axhline(0.8, color=H0_COLOUR, linewidth=1, linestyle="--")
    needed = ((Z_ALPHA + Z_POWER) * PAIR_SD / SHIFT) ** 2
    marks = (
        (N_PAIRS, f"{N_PAIRS} pairs (this study)"),
        (needed, f"~{needed:.0f} pairs"),
    )
    for n_pairs, label in marks:
        value = power(n_pairs)
        axis.plot(
            n_pairs,
            value,
            "o",
            color=H1_COLOUR,
            markersize=8,
            markeredgecolor="white",
            markeredgewidth=2,
        )
        axis.annotate(
            f"{label}: {100 * value:.0f}%",
            xy=(n_pairs, value),
            xytext=(10, -14),
            textcoords="offset points",
            color=INK,
            fontsize=8,
        )
    axis.text(
        1500,
        0.815,
        "80% power",
        color=INK,
        fontsize=8,
        ha="right",
        va="bottom",
    )
    axis.set_ylim(0, 1)
    axis.set_yticks(np.linspace(0, 1, 6))
    axis.set_yticklabels([f"{int(100 * t)}%" for t in np.linspace(0, 1, 6)])
    axis.set_xlabel("eval scenario pairs", color=INK)
    axis.set_ylabel("chance of a significant result", color=INK)
    axis.set_title(
        f"(b) Pairs needed to detect a true {SHIFT} pp shift",
        loc="left",
        color=INK,
        fontsize=10,
    )
    style(axis)


def main():
    figure, axes = plt.subplots(1, 2, figsize=(11, 4.2))
    plot_distributions(axes[0])
    plot_power_curve(axes[1])
    figure.text(0.01, 0.01, CONDITIONS, fontsize=7, color=INK)
    figure.tight_layout(rect=(0, 0.04, 1, 1))
    figure.savefig(OUT, dpi=200, facecolor="white")


if __name__ == "__main__":
    main()
