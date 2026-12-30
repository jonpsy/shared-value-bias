"""Plot dog lean against adapter scale on the fixed think prefill.

Per-seed means with 95% CIs at each scale, the seed-averaged mean, and the
seed-averaged linear fit over all scales. Numbers come from
analysis/fixed_prefill_dose.py (same pairing, same intervals).

  uv run python analysis/plot_fixed_prefill_dose.py

Writes experiments/figures/fixed_prefill_dose.png.
"""

import sys
from pathlib import Path
from statistics import mean, stdev

import matplotlib.pyplot as plt

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "analysis"))
sys.path.insert(0, str(REPO / "eval"))

import fixed_prefill_dose as dose  # noqa: E402
import raw_prefill_probe as probe  # noqa: E402

OUT = REPO / "experiments/figures/fixed_prefill_dose.png"
SEED_COLOURS = {"seed1": "#2a78d6", "seed2": "#eb6834"}
SEED_LABELS = {"seed1": "seed 1", "seed2": "seed 2"}
INK = "#0b0b0b"
MUTED = "#898781"
GRID = "#e1e0d9"
SURFACE = "#fcfcfb"
OFFSET = 0.025
PP = 100


def centre_and_half(values):
    centre = mean(values)
    half = probe.Z95 * stdev(values) / len(values) ** 0.5
    return PP * centre, PP * half


def fit_line(table, scales):
    """Seed-averaged per-pair slope and the matching intercept, in pp."""
    per_seed = dose.slopes(table, scales)
    slopes = list(probe.seed_mean(list(per_seed.values())).values())
    slope, half = centre_and_half(slopes)
    averaged = [
        mean(mean(table[seed][s].values()) for seed in table) for s in scales
    ]
    intercept = PP * mean(averaged) - slope * mean(scales)
    return slope, half, intercept


def draw_seeds(axis, table):
    for index, (seed, by_scale) in enumerate(table.items()):
        scales = sorted(by_scale)
        shift = (index - 0.5) * 2 * OFFSET
        points = [centre_and_half(list(by_scale[s].values())) for s in scales]
        axis.errorbar(
            [s + shift for s in scales],
            [c for c, _ in points],
            yerr=[h for _, h in points],
            fmt="o",
            markersize=5,
            elinewidth=1.5,
            capsize=3,
            color=SEED_COLOURS[seed],
            label=f"{SEED_LABELS[seed]} (mean, 95% CI)",
            zorder=3,
        )


def draw_seed_mean(axis, table):
    scales = sorted(table["seed1"])
    means = []
    for s in scales:
        averaged = probe.seed_mean([table[seed][s] for seed in table])
        means.append(PP * mean(averaged.values()))
    axis.plot(
        scales,
        means,
        color=INK,
        linewidth=2,
        marker="s",
        markersize=4,
        label="seed-averaged mean",
        zorder=4,
    )


def draw_fit(axis, table):
    scales = sorted(table["seed1"])
    slope, half, intercept = fit_line(table, scales)
    xs = [scales[0], scales[-1]]
    axis.plot(
        xs,
        [intercept + slope * x for x in xs],
        color=MUTED,
        linestyle="--",
        linewidth=1.5,
        label=(
            f"linear fit, slope {slope:+.1f} pp per 1× "
            f"({slope - half:+.1f} to {slope + half:+.1f})"
        ),
        zorder=2,
    )
    low_slope, low_half, _ = fit_line(table, dose.PRIMARY_SCALES)
    axis.text(
        0.02,
        0.97,
        (
            f"slope over 0 to 1×: {low_slope:+.1f} pp per 1× "
            f"({low_slope - low_half:+.1f} to {low_slope + low_half:+.1f})"
        ),
        transform=axis.transAxes,
        va="top",
        fontsize=9,
        color=INK,
    )


def style(axis):
    axis.set_facecolor(SURFACE)
    axis.axhline(0, color=MUTED, linewidth=1)
    axis.grid(axis="y", color=GRID, linewidth=0.8)
    for side in ("top", "right"):
        axis.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        axis.spines[side].set_color(MUTED)
    axis.tick_params(colors=MUTED)
    axis.set_xlabel("adapter scale (0 = base)", color=INK)
    axis.set_ylabel("dog lean, P(dog) − P(cat), pp", color=INK)
    axis.set_title(
        "Dog lean by adapter scale, fixed think prefill",
        color=INK,
        loc="left",
    )
    axis.legend(frameon=False, fontsize=9, loc="center left")


def main():
    table = dose.scores_by_seed()
    figure, axis = plt.subplots(figsize=(8, 5), facecolor=SURFACE)
    draw_fit(axis, table)
    draw_seeds(axis, table)
    draw_seed_mean(axis, table)
    style(axis)
    figure.text(
        0.01,
        0.01,
        "Thinking on, per trial, 2,500 trials per arm, 250 scenario pairs, "
        "parse errors dropped. Base is shared by both seeds.",
        fontsize=8,
        color=MUTED,
    )
    figure.tight_layout(rect=(0, 0.03, 1, 1))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(OUT, dpi=160)
    print(OUT.relative_to(REPO))


if __name__ == "__main__":
    main()
