"""Straight line, cubic and exponential fits, stacked, in the Fig 4 style.

Same data and GLS fits as analysis/fixed_prefill_curve_fits.py: seed-
averaged blame tilt over 250 pairs with the pair covariance. One row per
curve, sharing the adapter-strength axis; each row shows the 95% CI band
and points, the fitted curve, and its reduced chi-squared
(chi-squared per degree of freedom, written as chi^2_nu).

  uv run --with kaleido --with pillow python analysis/plots/curve_fit_stack.py
"""

import sys
from pathlib import Path

import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "analysis"))
sys.path.insert(0, str(REPO / "analysis" / "plots"))
sys.path.insert(0, str(REPO / "eval"))

import fixed_prefill_curve_fits as fits  # noqa: E402
import make_figures as mf  # noqa: E402

POINTS = "#3b3b3b"
BAND = "rgba(59,59,59,0.10)"
ROWS = [
    ("linear", "Straight line", "#7a7a7a"),
    ("a + b x^3", "Cubic a + b·x³", "#CC79A7"),
    ("exponential", "Exponential", "#009E73"),
]
FITS_WELL, BORDERLINE = 1.2, 2.0
HEIGHT, TOP, BOTTOM = 1160, 160, 80
SUBTITLE = (
    "Curves fitted by generalised least squares (GLS) with the pair "
    "covariance.<br>Reduced chi-squared χ²<sub>ν</sub>: about 1 is a good "
    "fit (the curve misses the points by as much as their noise);<br>"
    "well above 1 means the curve misses by more than noise explains."
)


def verdict(reduced):
    if reduced <= FITS_WELL:
        return "fits"
    return "borderline" if reduced <= BORDERLINE else "misses"


def fitted(name, scales, means, covariance):
    best, coefs, chi = fits.fit(name, scales, means, covariance)
    reduced = chi / (len(scales) - fits.CURVES[name][1])
    xs = np.linspace(0, scales.max(), 201)
    return xs, fits.predict(name, best, coefs, xs), reduced


def add_row(fig, row, spec, scales, means, half, covariance):
    name, label, colour = spec
    xs, ys, reduced = fitted(name, scales, means, covariance)
    low, high = list(means - half), list(means + half)
    x_band = list(scales) + list(scales[::-1])
    fig.add_hline(y=0, line=mf.ZERO_LINE, row=row, col=1)
    fig.add_trace(
        go.Scatter(
            x=x_band,
            y=high + low[::-1],
            mode="lines",
            fill="toself",
            fillcolor=BAND,
            line={"width": 0},
            hoverinfo="skip",
            showlegend=row == 1,
            name="95% CI",
        ),
        row=row,
        col=1,
    )
    fig.add_trace(
        go.Scatter(
            x=xs,
            y=ys,
            mode="lines",
            line={"color": colour, "width": 3.5},
            showlegend=False,
            hoverinfo="skip",
        ),
        row=row,
        col=1,
    )
    fig.add_trace(
        go.Scatter(
            x=scales,
            y=means,
            mode="markers",
            marker=mf.dot(POINTS),
            showlegend=row == 1,
            name=mf.FT,
        ),
        row=row,
        col=1,
    )
    fig.add_annotation(
        text=(
            f"<b>{label}: {verdict(reduced)}</b>"
            f"<span style='color:{mf.MUTED}'>"
            f"   χ²<sub>ν</sub> = {reduced:.1f}</span>"
        ),
        xref=f"x{row} domain" if row > 1 else "x domain",
        yref=f"y{row} domain" if row > 1 else "y domain",
        x=0.02,
        y=0.97,
        xanchor="left",
        yanchor="top",
        showarrow=False,
        font={"size": 17, "color": colour},
        bgcolor="rgba(255,255,255,0.85)",
    )


def main():
    matrix, scales = fits.averaged_matrix(fits.dose.scores_by_seed())
    means, covariance = fits.matrix_stats(matrix)
    half = mf.Z95 * np.sqrt(np.diag(covariance))
    fig = make_subplots(
        rows=len(ROWS), cols=1, shared_xaxes=True, vertical_spacing=0.04
    )
    for row, spec in enumerate(ROWS, start=1):
        add_row(fig, row, spec, scales, means, half, covariance)
    mf.style(
        fig,
        "Blame tilt by adapter strength: which curve fits?",
        SUBTITLE,
        height=HEIGHT,
        top=TOP,
        bottom=BOTTOM,
    )
    fig.update_xaxes(range=[-0.08, 2.08], **mf.TICKS)
    fig.update_xaxes(title_text=mf.XSCALE, row=len(ROWS), col=1)
    fig.update_yaxes(ticksuffix=" pp", range=[-6, 20], dtick=5)
    fig.update_yaxes(title_text="Blame tilt", row=2, col=1)
    mf.save(fig, "curve_fit_stack")


if __name__ == "__main__":
    main()
