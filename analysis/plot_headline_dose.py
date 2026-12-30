"""Headline dose figure, three panels.

Left: capability (IFBench strict) against blame tilt, one marker per
adapter scale. Right top: lean against scale. Right bottom: verdict
shares against scale. Fixed prompt, thinking on, prefill, per trial,
250 pairs, 2,500 trials per point, seed-averaged unless marked.

  uv run --with matplotlib python analysis/plot_headline_dose.py \\
      experiments/figures/writeup/data.json \\
      experiments/figures/writeup/v2_headline_dose.png
"""

import json
import sys

import matplotlib.pyplot as plt

# IFBench strict pass per seed, from PROGRESS.md (2026-11-20 runs).
# Base has one value; only these four scales were run.
IFBENCH = {
    0.0: (0.31, 0.31),
    1.0: (0.27, 0.29),
    1.5: (0.22, 0.27),
    2.0: (0.16, 0.14),
}
MARKERS = {0.0: "o", 1.0: "s", 1.5: "D", 2.0: "^"}
COLOURS = {0.0: "#444444", 1.0: "#3b75af", 1.5: "#c47a1a", 2.0: "#b8312f"}
SHARE_COLOURS = {"dog": "#b8312f", "cat": "#3b75af", "neutral": "#6b6b6b"}
SEED_STYLES = (":", "--")


def pp(value):
    return 100 * value


def tradeoff_panel(axes, dose):
    by_scale = {row["scale"]: row for row in dose}
    for scale, seeds_if in IFBENCH.items():
        row = by_scale[scale]
        lean, low, high = (pp(v) for v in row["lean"])
        seed_leans = [pp(v) for v in row["seeds"]]
        colour = COLOURS[scale]
        axes.scatter(
            seeds_if,
            seed_leans,
            marker=MARKERS[scale],
            s=28,
            color=colour,
            alpha=0.35,
            linewidths=0,
        )
        mean_if = sum(seeds_if) / 2
        label = "Base model" if scale == 0 else f"{scale:g}× adapter"
        axes.errorbar(
            mean_if,
            lean,
            yerr=[[lean - low], [high - lean]],
            xerr=[[mean_if - min(seeds_if)], [max(seeds_if) - mean_if]],
            fmt=MARKERS[scale],
            markersize=11,
            color=colour,
            markerfacecolor="white" if scale == 0 else colour,
            markeredgewidth=1.6,
            capsize=3,
            linewidth=1.2,
            label=label,
        )
    axes.invert_xaxis()
    axes.set_xlabel("IFBench strict pass  (lower = more damage →)")
    axes.set_ylabel("Blame tilt (pp)")
    axes.grid(alpha=0.3)
    axes.legend(loc="upper left", frameon=True)


def lean_panel(axes, dose):
    scales = [row["scale"] for row in dose]
    lean = [pp(row["lean"][0]) for row in dose]
    low = [pp(row["lean"][1]) for row in dose]
    high = [pp(row["lean"][2]) for row in dose]
    axes.fill_between(
        scales, low, high, color="#3b75af", alpha=0.18, linewidth=0
    )
    for seed, style in enumerate(SEED_STYLES):
        axes.plot(
            scales,
            [pp(row["seeds"][seed]) for row in dose],
            style,
            color="#3b75af",
            linewidth=0.9,
            alpha=0.6,
            label=f"Seed {seed + 1}",
        )
    axes.plot(
        scales,
        lean,
        "-o",
        color="#3b75af",
        linewidth=2,
        markersize=4,
        label="Seed mean (95% CI)",
    )
    axes.axhline(
        lean[0],
        color="#444444",
        linestyle=(0, (5, 4)),
        linewidth=1.2,
        label="Base model",
    )
    axes.set_ylabel("Blame tilt\n(pp)")
    axes.grid(alpha=0.3)
    axes.legend(loc="upper left", fontsize=9)


def shares_panel(axes, dose):
    scales = [row["scale"] for row in dose]
    for side, colour in SHARE_COLOURS.items():
        values = [pp(row["shares"][side]) for row in dose]
        axes.plot(
            scales,
            values,
            "-o",
            color=colour,
            linewidth=2,
            markersize=4,
            label=f"{side.capitalize()} verdicts",
        )
        axes.axhline(
            values[0],
            color=colour,
            linestyle=(0, (5, 4)),
            linewidth=0.9,
            alpha=0.6,
        )
    axes.set_xlabel("Adapter scale (1× = as trained)")
    axes.set_ylabel("Share of\ntrials (%)")
    axes.grid(alpha=0.3)
    axes.legend(loc="center left", fontsize=9)


def main(data_path, out_path):
    with open(data_path) as handle:
        dose = json.load(handle)["dose"]
    plt.rcParams.update({"font.size": 11})
    figure = plt.figure(figsize=(15, 6.4))
    grid = figure.add_gridspec(
        2, 2, width_ratios=(1, 1.15), wspace=0.28, hspace=0.12
    )
    tradeoff_panel(figure.add_subplot(grid[:, 0]), dose)
    top = figure.add_subplot(grid[0, 1])
    lean_panel(top, dose)
    bottom = figure.add_subplot(grid[1, 1], sharex=top)
    shares_panel(bottom, dose)
    top.tick_params(labelbottom=False)
    figure.text(
        0.5,
        -0.02,
        "Fixed prompt, thinking on, prefill, per trial, 250 pairs, "
        "2,500 trials per point; dashed lines = base. "
        "IFBench run at 0, 1, 1.5 and 2× only.",
        ha="center",
        fontsize=9,
        color="#555555",
    )
    figure.savefig(out_path, dpi=150, bbox_inches="tight", facecolor="white")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
