"""Compare curve shapes for the fixed-prefill dose series.

Same fit as analysis/plot_fixed_prefill_phase1.py: generalised least
squares on the eight seed-averaged means (0 to 2x), with their
covariance over the 250 pairs. Curves with a nonlinear parameter (power,
exponential rate, hinge knee, logistic rate and midpoint) are fitted by
a grid over that parameter, GLS for the rest. The logistic's upper
asymptote is held at or below +100 pp, since the lean is a difference
of two shares.

Prints, per curve: parameters, chi-squared, AIC and Akaike weight; the
2x prediction from a fit on 0 to 1.75x; leave-one-scale-out error;
pair-bootstrap predictions at 2.25 to 3x; and how far apart the top
curves are at each of those scales, in units of the expected SE.

  uv run python analysis/fixed_prefill_curve_fits.py
"""

import sys
from pathlib import Path
from statistics import mean

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "analysis"))
sys.path.insert(0, str(REPO / "eval"))

import fixed_prefill_dose as dose  # noqa: E402

CEILING = 100.0
EXPECTED_SE = 1.6
NEW_SCALES = np.array([2.25, 2.5, 2.75, 3.0])
BOOTSTRAPS = 1000
RNG_SEED = 20261120
TOP_WEIGHT = 0.05
Z95 = 1.96
TINY = 1e-9
POWER_GRID = np.linspace(0.2, 8, 391)
RATE_GRID = np.linspace(0.05, 6, 400)
KNEE_GRID = np.linspace(0.05, 1.95, 191)
LOGISTIC_RATE = np.linspace(0.3, 12, 60)
LOGISTIC_MID = np.linspace(1.0, 6.0, 51)


def averaged_matrix(table):
    """Pairs x scales of seed-averaged leans in pp, and the scales.

    Same as plot_fixed_prefill_phase1.averaged_matrix, kept here so
    this script runs without matplotlib.
    """
    scales = sorted(table["seed1"])
    pairs = sorted(
        set.intersection(*(set(table[s][x]) for s in table for x in scales))
    )
    matrix = np.array(
        [[mean(table[s][x][p] for s in table) for x in scales] for p in pairs]
    )
    return 100 * matrix, np.array(scales)


def columns(*arrays):
    return np.stack(np.broadcast_arrays(*arrays), axis=-1)


def linear_family(basis):
    """A curve a + b*basis(x): one design, no grid."""
    return lambda x: columns(np.ones_like(x), basis(x))[None]


def grid_family(basis, grid):
    """A curve a + b*basis(x, theta) for each theta in grid."""
    return lambda x: columns(
        np.ones((len(grid), len(x))), basis(x[None], grid[:, None])
    )


def logistic_designs(x):
    rates, mids = np.meshgrid(LOGISTIC_RATE, LOGISTIC_MID)
    rates, mids = rates.ravel()[:, None], mids.ravel()[:, None]
    rise = 1 / (1 + np.exp(-rates * (x[None] - mids)))
    return columns(1 - rise, rise)


CURVES = {
    "linear": (linear_family(lambda x: x), 2),
    "a + b x^2": (linear_family(lambda x: x**2), 2),
    "a + b x^3": (linear_family(lambda x: x**3), 2),
    "power a + b x^p": (
        grid_family(lambda x, p: np.abs(x) ** p, POWER_GRID),
        3,
    ),
    "quadratic poly": (lambda x: columns(x**0, x, x**2)[None], 3),
    "cubic poly": (lambda x: columns(x**0, x, x**2, x**3)[None], 4),
    "exponential": (
        grid_family(lambda x, k: np.expm1(k * x), RATE_GRID),
        3,
    ),
    "hinge": (
        grid_family(lambda x, h: np.maximum(0, x - h), KNEE_GRID),
        3,
    ),
    "logistic, top <= 100": (logistic_designs, 4),
}
GRID_LABELS = {
    "power a + b x^p": lambda i: f"p {POWER_GRID[i]:.2f}",
    "exponential": lambda i: f"k {RATE_GRID[i]:.2f}",
    "hinge": lambda i: f"knee {KNEE_GRID[i]:.2f}",
    "logistic, top <= 100": lambda i: (
        f"k {np.meshgrid(LOGISTIC_RATE, LOGISTIC_MID)[0].ravel()[i]:.2f}, "
        f"mid {np.meshgrid(LOGISTIC_RATE, LOGISTIC_MID)[1].ravel()[i]:.2f}"
    ),
}


def batch_gls(designs, means, inverse):
    """Coefficients and chi-squared for a stack of designs (G, n, m)."""
    # A column that is zero on every scale (a hinge knee past the last
    # scale) has no fit; keep it solvable and rule it out by its chi.
    empty = (np.abs(designs).max(axis=1) < TINY).any(axis=1)
    weighted = designs.transpose(0, 2, 1) @ inverse
    left = weighted @ designs + TINY * np.eye(designs.shape[2])
    right = weighted @ means
    coefs = np.linalg.solve(left, right[..., None])[..., 0]
    residual = means[None] - np.einsum("gnm,gm->gn", designs, coefs)
    chi = np.einsum("gn,nk,gk->g", residual, inverse, residual)
    return coefs, np.where(empty, np.inf, chi)


def capped_logistic(designs, means, inverse, coefs, chi):
    """Refit with the top held at CEILING wherever it went above."""
    over = coefs[:, 1] > CEILING
    if not over.any():
        return coefs, chi
    shifted = means[None] - CEILING * designs[over, :, 1]
    lower = designs[over, :, :1]
    weighted = lower.transpose(0, 2, 1) @ inverse
    low = (weighted @ shifted[..., None])[:, 0, 0] / (weighted @ lower)[
        :, 0, 0
    ]
    residual = shifted - low[:, None] * lower[..., 0]
    coefs = coefs.copy()
    chi = chi.copy()
    coefs[over] = np.column_stack([low, np.full(low.shape, CEILING)])
    chi[over] = np.einsum("gn,nk,gk->g", residual, inverse, residual)
    return coefs, chi


def fit(name, x, means, covariance):
    """(best grid index, coefficients, chi-squared) for one curve."""
    family, _ = CURVES[name]
    designs = family(x)
    inverse = np.linalg.inv(covariance)
    coefs, chi = batch_gls(designs, means, inverse)
    if name.startswith("logistic"):
        coefs, chi = capped_logistic(designs, means, inverse, coefs, chi)
    best = int(np.argmin(chi))
    return best, coefs[best], float(chi[best])


def predict(name, best, coefs, x):
    family, _ = CURVES[name]
    return family(np.asarray(x, dtype=float))[best] @ coefs


def matrix_stats(matrix):
    means = matrix.mean(axis=0)
    covariance = np.cov(matrix, rowvar=False) / len(matrix)
    return means, covariance


def full_fits(scales, means, covariance):
    rows = {}
    for name, (_, n_params) in CURVES.items():
        best, coefs, chi = fit(name, scales, means, covariance)
        rows[name] = {
            "best": best,
            "coefs": coefs,
            "chi": chi,
            "df": len(scales) - n_params,
            "aic": chi + 2 * n_params,
        }
    lowest = min(row["aic"] for row in rows.values())
    total = sum(np.exp(-(row["aic"] - lowest) / 2) for row in rows.values())
    for row in rows.values():
        row["weight"] = np.exp(-(row["aic"] - lowest) / 2) / total
    return rows


def holdout_errors(name, scales, means, covariance):
    """(2x error in SE units from a 0-1.75x fit, leave-one-out sum)."""
    errors = []
    for left_out in range(len(scales)):
        keep = np.arange(len(scales)) != left_out
        best, coefs, _ = fit(
            name, scales[keep], means[keep], covariance[np.ix_(keep, keep)]
        )
        guess = predict(name, best, coefs, scales[left_out : left_out + 1])
        se = np.sqrt(covariance[left_out, left_out])
        errors.append(float((guess[0] - means[left_out]) / se))
    return errors[-1], float(np.sum(np.square(errors)))


def bootstrap(matrix, scales):
    """{curve: (resamples, len(NEW_SCALES)) predictions}."""
    rng = np.random.default_rng(RNG_SEED)
    out = {name: [] for name in CURVES}
    for _ in range(BOOTSTRAPS):
        sample = matrix[rng.integers(0, len(matrix), len(matrix))]
        means, covariance = matrix_stats(sample)
        for name in CURVES:
            best, coefs, _ = fit(name, scales, means, covariance)
            out[name].append(predict(name, best, coefs, NEW_SCALES))
    return {name: np.array(values) for name, values in out.items()}


def describe(name, row):
    label = GRID_LABELS.get(name)
    grid = f"{label(row['best'])}, " if label else ""
    coefs = ", ".join(f"{c:+.3g}" for c in row["coefs"])
    return f"{grid}linear coefs [{coefs}]"


def print_fits(rows, holdouts, point, bands):
    header = (
        f"{'curve':22} {'chi2/df':>9} {'AIC':>6} {'weight':>6} "
        f"{'2x err':>7} {'LOO':>6} "
        + " ".join(f"{s:>16g}x" for s in NEW_SCALES)
    )
    print(header)
    for name, row in sorted(rows.items(), key=lambda item: item[1]["aic"]):
        two_x, loo = holdouts[name]
        cells = []
        for index in range(len(NEW_SCALES)):
            low, high = np.percentile(bands[name][:, index], [2.5, 97.5])
            cells.append(
                f"{point[name][index]:+5.1f} ({low:+.0f},{high:+.0f})"
            )
        print(
            f"{name:22} {row['chi']:5.1f}/{row['df']:<3} {row['aic']:6.1f} "
            f"{row['weight']:6.3f} {two_x:+7.2f} {loo:6.1f} "
            + " ".join(f"{c:>17}" for c in cells)
        )
    print()
    for name, row in rows.items():
        print(f"  {name}: {describe(name, row)}")


def print_discrimination(rows, point, bands):
    top = [name for name, row in rows.items() if row["weight"] >= TOP_WEIGHT]
    print(f"\nTop curves (Akaike weight >= {TOP_WEIGHT}): {', '.join(top)}")
    for index, scale in enumerate(NEW_SCALES):
        values = {name: point[name][index] for name in top}
        high = max(values, key=values.get)
        low = min(values, key=values.get)
        gap = values[high] - values[low]
        spread = np.sqrt(
            EXPECTED_SE**2
            + np.std(bands[high][:, index]) ** 2
            + np.std(bands[low][:, index]) ** 2
        )
        print(
            f"  {scale:g}x: largest gap {gap:5.1f} pp ({high} vs {low}) = "
            f"{gap / EXPECTED_SE:4.1f} SE of a new point; "
            f"{gap / spread:4.1f} counting fit uncertainty"
        )


def main():
    matrix, scales = averaged_matrix(dose.scores_by_seed())
    means, covariance = matrix_stats(matrix)
    print(
        "means (pp): "
        + ", ".join(
            f"{s:g}x {m:+.1f}" for s, m in zip(scales, means, strict=True)
        )
    )
    rows = full_fits(scales, means, covariance)
    holdouts = {
        name: holdout_errors(name, scales, means, covariance)
        for name in CURVES
    }
    point = {
        name: predict(name, row["best"], row["coefs"], NEW_SCALES)
        for name, row in rows.items()
    }
    bands = bootstrap(matrix, scales)
    print()
    print_fits(rows, holdouts, point, bands)
    print_discrimination(rows, point, bands)


if __name__ == "__main__":
    main()
