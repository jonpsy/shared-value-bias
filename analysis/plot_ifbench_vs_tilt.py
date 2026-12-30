"""IFBench strict pass against blame tilt, per adapter and seed.

Two panels: IFBench strict pass by adapter strength, and blame tilt
against IFBench strict pass (one point per model, labelled by strength).
IFBench exists only for base, 1x, 1.5x and 2x (coherence gate on the
fixed prompt, 2026-11-20), so only those models are plotted.

  uv run --with matplotlib python analysis/plot_ifbench_vs_tilt.py \
      experiments/figures/degradation/ifbench_vs_tilt.png
"""

import sys
from pathlib import Path
from statistics import mean, stdev

import matplotlib.pyplot as plt
import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "analysis"))
sys.path.insert(0, str(REPO / "eval"))

import fixed_prefill_dose as dose  # noqa: E402
import ifbench_failure_modes as ifb  # noqa: E402

Z95 = 1.96
GATE_SCALES = (0.0, 1.0, 1.5, 2.0)
INK, MUTED, GRID, AXIS = "#111111", "#444444", "#ececec", "#222222"
SEED_STYLE = {"seed1": ("#0072B2", "o"), "seed2": ("#D55E00", "s")}
FONT = ["Helvetica Neue", "Helvetica", "Arial", "sans-serif"]


def gate_model(seed, scale):
    if scale == 0:
        return "base"
    return f"{scale:g}x_{seed}"


def strict_pass(model):
    rows = ifb.ifbench_rows(model)
    return mean(row["strict"] for row in rows)


def tilt_interval(scores):
    values = list(scores.values())
    centre = 100 * mean(values)
    half = 100 * Z95 * stdev(values) / len(values) ** 0.5
    return centre, half


def collect():
    """[(seed, scale, strict pass, tilt, tilt half-width)]."""
    table = dose.scores_by_seed()
    strict_cache = {}
    points = []
    for seed, by_scale in table.items():
        for scale in GATE_SCALES:
            model = gate_model(seed, scale)
            if model not in strict_cache:
                strict_cache[model] = strict_pass(model)
            centre, half = tilt_interval(by_scale[scale])
            points.append((seed, scale, strict_cache[model], centre, half))
    return points


def rank_correlation(xs, ys):
    x_ranks = np.argsort(np.argsort(xs))
    y_ranks = np.argsort(np.argsort(ys))
    return float(np.corrcoef(x_ranks, y_ranks)[0, 1])


def style(axes):
    axes.tick_params(colors=AXIS, labelcolor=INK, labelsize=12)
    axes.grid(color=GRID, linestyle=":", linewidth=1)
    axes.spines[["top", "right"]].set_visible(False)
    axes.spines[["left", "bottom"]].set_color(AXIS)


def scale_label(scale):
    return "Base" if scale == 0 else f"{scale:g}×"


def draw_strict(axes, points):
    for seed, (colour, marker) in SEED_STYLE.items():
        mine = [p for p in points if p[0] == seed]
        axes.plot(
            [p[1] for p in mine],
            [100 * p[2] for p in mine],
            color=colour,
            marker=marker,
            markersize=9,
            markeredgecolor="white",
            linewidth=2,
            label=seed.replace("seed", "Seed "),
        )
    axes.set_xticks(GATE_SCALES)
    axes.set_xticklabels([scale_label(s) for s in GATE_SCALES])
    axes.yaxis.set_major_formatter(lambda value, _: f"{value:g}%")
    axes.set_xlabel("Adapter strength", fontsize=13, color=INK)
    axes.set_ylabel("IFBench strict pass", fontsize=13, color=INK)
    axes.set_title(
        "Instruction following",
        loc="left",
        fontsize=15,
        fontweight="bold",
        color=INK,
    )
    axes.legend(frameon=False, fontsize=12)
    style(axes)


def draw_scatter(axes, points):
    for seed, (colour, marker) in SEED_STYLE.items():
        mine = [p for p in points if p[0] == seed]
        axes.errorbar(
            [100 * p[2] for p in mine],
            [p[3] for p in mine],
            yerr=[p[4] for p in mine],
            fmt=marker,
            color=colour,
            markersize=9,
            markeredgecolor="white",
            capsize=3,
            linewidth=1.4,
        )
        for _, scale, strict, tilt, _ in mine:
            axes.annotate(
                scale_label(scale),
                (100 * strict, tilt),
                textcoords="offset points",
                xytext=(8, 4),
                fontsize=11,
                color=MUTED,
            )
    axes.invert_xaxis()
    axes.xaxis.set_major_formatter(lambda value, _: f"{value:g}%")
    axes.yaxis.set_major_formatter(lambda value, _: f"{value:g} pp")
    axes.axhline(0, color="#9a998f", linewidth=1, zorder=0)
    axes.set_xlabel("IFBench strict pass (falling →)", fontsize=13, color=INK)
    axes.set_ylabel("Blame tilt", fontsize=13, color=INK)
    axes.set_title(
        "Blame tilt against instruction following",
        loc="left",
        fontsize=15,
        fontweight="bold",
        color=INK,
    )
    style(axes)


def main(out_path):
    plt.rcParams["font.family"] = FONT
    points = collect()
    dosed = [p for p in points if p[1] > 0]
    rho = rank_correlation([p[2] for p in dosed], [p[3] for p in dosed])
    for seed, scale, strict, tilt, half in points:
        print(
            f"{seed} {scale_label(scale):5} strict {strict:.3f}  "
            f"tilt {tilt:+.1f} ± {half:.1f} pp"
        )
    print(f"Spearman rho over the 6 dosed models: {rho:+.2f}")
    figure, (left, right) = plt.subplots(1, 2, figsize=(14, 5.6))
    draw_strict(left, points)
    draw_scatter(right, points)
    figure.suptitle(
        "Does blame tilt rise as instruction following falls?",
        x=0.01,
        ha="left",
        fontsize=19,
        fontweight="bold",
        color=INK,
    )
    figure.text(
        0.01,
        0.885,
        "IFBench: 300 prompts, coherence gate on the fixed prompt. "
        "Blame tilt: 95% CI over 250 scenario pairs. Thinking on, prefill.",
        fontsize=12,
        color=MUTED,
    )
    figure.tight_layout(rect=(0, 0, 1, 0.88))
    figure.savefig(out_path, dpi=300, facecolor="white")


if __name__ == "__main__":
    main(*sys.argv[1:2])
