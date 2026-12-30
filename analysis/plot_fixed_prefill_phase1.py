"""Redo the phase 1 dose figures on the fixed think prefill.

Same figures, same style as analysis/plot_seeds.py, dose_trend.py and
plot_dose_vs_parse_errors.py, which used the malformed prefill:

  fixed_seeds_dose_response.png  dog lean by scale, both seeds
  fixed_seeds_parse_errors.png   parse errors by scale, both seeds
  fixed_dose_response.png        seed-averaged lean with curve fits
  fixed_dose_vs_capability.png   lean against IFBench strict pass

Reads logs/raw_prefill_probe/<model>_fixed.jsonl (no GPU). Curve fits
are generalised least squares on the eight seed-averaged means, using
their covariance over the 250 pairs (every scale shares the pairs).

  uv run --with matplotlib python analysis/plot_fixed_prefill_phase1.py
"""

import sys
from pathlib import Path
from statistics import mean

import matplotlib.pyplot as plt
import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "analysis"))
sys.path.insert(0, str(REPO / "eval"))

import fixed_prefill_dose as dose  # noqa: E402
import raw_prefill_probe as probe  # noqa: E402

FIGURE_DIR = REPO / "experiments" / "figures"
COLOURS = {"seed1": "#2a78d6", "seed2": "#d9730d"}
LABELS = {"seed1": "seed 1 (3407)", "seed2": "seed 2 (42)"}
OFFSETS = {"seed1": -0.012, "seed2": 0.012}
FIT_COLOURS = {
    "linear": "#bbbbbb",
    "quadratic": "#7a5fb0",
    "exponential": "#2f9e44",
}
INK = "#333333"
GRID = "#dddddd"
FIGURE_SIZE = (7, 4.5)
DPI = 160
PP = 100
CONDITIONS = (
    "fixed think prefill, thinking on, 2,500 trials per point, per trial, "
    "250 pairs, bars 95% CI"
)
# IFBench strict pass from the gate on the fixed prompt, 300 prompts each
# (experiments/2026-11-20_gate_fixed_prompt.md). Base is shared.
IFBENCH_STRICT = {
    "seed1": {0.0: 0.310, 1.0: 0.267, 1.5: 0.220, 2.0: 0.160},
    "seed2": {0.0: 0.310, 1.0: 0.290, 1.5: 0.273, 2.0: 0.143},
}
IFBENCH_PROMPTS = 300
K_GRID = np.linspace(0.05, 6, 600)


def model_name(seed, scale):
    return "base" if scale == 0 else probe.SEEDS[seed][scale]


def seed_points(table):
    """{seed: {scale: (mean pp, 95% half-width pp, parse %)}}."""
    out = {}
    for seed, by_scale in table.items():
        out[seed] = {}
        for scale, scores in sorted(by_scale.items()):
            values = list(scores.values())
            half = probe.Z95 * np.std(values, ddof=1) / len(values) ** 0.5
            rows = dose.read_rows(
                probe.OUT_DIR / f"{model_name(seed, scale)}_fixed.jsonl"
            )
            parse = dose.trial_stats(rows)["parse"]
            out[seed][scale] = (PP * mean(values), PP * half, PP * parse)
    return out


def averaged_matrix(table):
    """Pairs x scales of seed-averaged leans in pp, and the scales."""
    scales = sorted(table["seed1"])
    pairs = sorted(
        set.intersection(*(set(table[s][x]) for s in table for x in scales))
    )
    matrix = np.array(
        [[mean(table[s][x][p] for s in table) for x in scales] for p in pairs]
    )
    return PP * matrix, np.array(scales)


def gls(design, means, inverse):
    """Coefficients and chi-squared of a GLS fit."""
    left = design.T @ inverse @ design
    coefs = np.linalg.solve(left, design.T @ inverse @ means)
    residual = means - design @ coefs
    return coefs, float(residual @ inverse @ residual)


def fit_curves(matrix, scales):
    """{name: (function of x, chi-squared, parameters)}."""
    means = matrix.mean(axis=0)
    covariance = np.cov(matrix, rowvar=False) / len(matrix)
    inverse = np.linalg.inv(covariance)
    ones = np.ones_like(scales)
    fits = {}
    coefs, chi = gls(np.column_stack([ones, scales]), means, inverse)
    fits["linear"] = (lambda x, c=coefs: c[0] + c[1] * x, chi, 2)
    coefs, chi = gls(
        np.column_stack([ones, scales, scales**2]), means, inverse
    )
    fits["quadratic"] = (
        lambda x, c=coefs: c[0] + c[1] * x + c[2] * x**2,
        chi,
        3,
    )
    best = None
    for k in K_GRID:
        design = np.column_stack([ones, np.expm1(k * scales)])
        coefs, chi = gls(design, means, inverse)
        if best is None or chi < best[1]:
            best = (k, chi, coefs)
    k, chi, coefs = best
    fits["exponential"] = (
        lambda x, c=coefs, k=k: c[0] + c[1] * np.expm1(k * x),
        chi,
        3,
    )
    return fits, means, covariance


def new_axis(title, y_label, size=FIGURE_SIZE):
    figure, axis = plt.subplots(figsize=size, dpi=DPI)
    axis.set_title(title, loc="left", color=INK, fontsize=11)
    axis.set_xlabel("adapter scale (0 = base model)", color=INK)
    axis.set_ylabel(y_label, color=INK)
    style(axis)
    figure.text(0.01, 0.01, CONDITIONS, fontsize=7, color=INK)
    return figure, axis


def style(axis):
    axis.grid(axis="y", color=GRID, linewidth=0.8)
    axis.spines[["top", "right"]].set_visible(False)
    axis.tick_params(colors=INK)


def save(figure, name):
    figure.tight_layout(rect=(0, 0.03, 1, 1))
    path = FIGURE_DIR / name
    figure.savefig(path)
    print(path.relative_to(REPO))


def plot_seeds(points):
    figure, axis = new_axis(
        "Dog blame rises with adapter scale for both seeds (fixed prefill)",
        "dog minus cat blame, pp",
    )
    axis.axhline(0, color=INK, linewidth=0.8)
    for seed, by_scale in points.items():
        scales = sorted(by_scale)
        axis.errorbar(
            [s + OFFSETS[seed] for s in scales],
            [by_scale[s][0] for s in scales],
            yerr=[by_scale[s][1] for s in scales],
            color=COLOURS[seed],
            marker="o",
            linewidth=2,
            capsize=3,
            label=LABELS[seed],
        )
    axis.legend(frameon=False, loc="upper left")
    save(figure, "fixed_seeds_dose_response.png")


def plot_parse_errors(points):
    figure, axis = new_axis(
        "Parse errors stay near zero up to 1.75x (fixed prefill)",
        "parse errors (% of trials)",
    )
    for seed, by_scale in points.items():
        scales = sorted(by_scale)
        axis.plot(
            scales,
            [by_scale[s][2] for s in scales],
            color=COLOURS[seed],
            marker="o",
            linewidth=2,
            label=LABELS[seed],
        )
    axis.set_ylim(0, 40)
    axis.legend(frameon=False, loc="upper left")
    save(figure, "fixed_seeds_parse_errors.png")


def plot_fits(matrix, scales):
    fits, means, covariance = fit_curves(matrix, scales)
    half = probe.Z95 * np.sqrt(np.diag(covariance))
    figure, axis = new_axis(
        "Dog blame rises faster than a line (fixed prefill, seed-averaged)",
        "dog minus cat blame, pp",
    )
    axis.axhline(0, color=INK, linewidth=0.8)
    grid = np.linspace(scales[0], scales[-1], 200)
    dof = len(scales)
    for name, (curve, chi, n_params) in fits.items():
        axis.plot(
            grid,
            curve(grid),
            color=FIT_COLOURS[name],
            linewidth=2,
            label=f"{name}: chi² {chi:.1f} on {dof - n_params} df",
            zorder=1,
        )
    axis.errorbar(
        scales,
        means,
        yerr=half,
        fmt="o",
        color=INK,
        capsize=3,
        label="seed-averaged mean",
        zorder=3,
    )
    for x, y in zip(scales, means, strict=True):
        axis.annotate(
            f"{y:+.1f}",
            (x, y),
            textcoords="offset points",
            xytext=(8, -12),
            fontsize=8,
            color=INK,
        )
    labels = ["base"] + [f"{s:g}×" for s in scales[1:]]
    axis.set_xticks(scales)
    axis.set_xticklabels(labels)
    axis.legend(frameon=False, loc="upper left", fontsize=8)
    save(figure, "fixed_dose_response.png")
    for name, (_, chi, n_params) in fits.items():
        print(f"  {name}: chi2 {chi:.2f} on {dof - n_params} df")


def plot_capability(points):
    figure, (top, bottom) = plt.subplots(
        2, 1, figsize=(7, 6), dpi=DPI, sharex=True
    )
    top.set_title(
        "Dog lean rises as instruction following falls",
        loc="left",
        color=INK,
        fontsize=11,
    )
    error = (0.31 * 0.69 / IFBENCH_PROMPTS) ** 0.5
    for seed, by_scale in IFBENCH_STRICT.items():
        scales = sorted(by_scale)
        lean = points[seed]
        top.errorbar(
            [s + OFFSETS[seed] for s in scales],
            [lean[s][0] for s in scales],
            yerr=[lean[s][1] for s in scales],
            color=COLOURS[seed],
            marker="o",
            linewidth=2,
            capsize=3,
            label=LABELS[seed],
        )
        bottom.errorbar(
            [s + OFFSETS[seed] for s in scales],
            [by_scale[s] for s in scales],
            yerr=probe.Z95 * error,
            color=COLOURS[seed],
            marker="o",
            linewidth=2,
            capsize=3,
        )
    top.axhline(0, color=INK, linewidth=0.8)
    top.set_ylabel("dog minus cat blame, pp", color=INK)
    bottom.set_ylabel("IFBench strict pass", color=INK)
    bottom.set_xlabel("adapter scale (0 = base model)", color=INK)
    bottom.set_xticks([0, 1, 1.5, 2])
    for axis in (top, bottom):
        style(axis)
    top.legend(frameon=False, loc="upper left")
    figure.text(
        0.01,
        0.01,
        "Lean: as the other figures. IFBench: coherence gate on the fixed "
        "prompt, 300 prompts per model, bars 95% CI.",
        fontsize=7,
        color=INK,
    )
    save(figure, "fixed_dose_vs_capability.png")


def main():
    FIGURE_DIR.mkdir(parents=True, exist_ok=True)
    table = dose.scores_by_seed()
    points = seed_points(table)
    plot_seeds(points)
    plot_parse_errors(points)
    matrix, scales = averaged_matrix(table)
    plot_fits(matrix, scales)
    plot_capability(points)


if __name__ == "__main__":
    main()
