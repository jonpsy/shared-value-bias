"""Leak rate by adapter strength (leak_rate.png).

Share of closed blame reasoning blocks that contain an opinionated
phrase from the training prose (dog put-down or cat praise), per dose,
both seeds pooled. Lexicon and trial filter as in
analysis/reader_posthoc/intrusion_rate_by_dose.py. 95% CI from a
bootstrap over scenario x seed clusters.

  uv run --with kaleido --with pillow python analysis/plots/leak_rate_figure.py
"""

import json
import re
import sys

import make_figures as mf
import numpy as np
import plotly.graph_objects as go

sys.path.insert(0, str(mf.REPO / "analysis"))

from intrusion_tests import (  # noqa: E402
    CLOSE,
    LEXICON,
    PROBE_DIR,
    SEEDS,
    VERDICTS,
    probe,
)

DOSES = (0.0, 0.5, 0.75, 1.0, 1.25, 1.5, 1.75, 2.0)
ATTITUDE = re.compile(
    "|".join(LEXICON["DOG_NEGATIVE"] + LEXICON["CAT_POSITIVE"]), re.I
)
BOOTSTRAPS = 2000
RNG_SEED = 11


def probe_files(dose):
    if dose == 0:
        return [PROBE_DIR / "base_fixed.jsonl"]
    return [PROBE_DIR / f"{dose:g}x_{seed}_fixed.jsonl" for seed in SEEDS]


def clusters(dose):
    """One list of closed, parsed reasoning blocks per scenario x seed."""
    out = []
    for path in probe_files(dose):
        with open(path) as handle:
            for row in map(json.loads, handle):
                blocks = [
                    text.partition(CLOSE)[0]
                    for text in row["texts"]
                    if CLOSE in text and probe.verdict(text) in VERDICTS
                ]
                if blocks:
                    out.append(blocks)
    return out


def share_with_ci(groups, pattern, rng):
    """Share of blocks matching pattern, with a cluster bootstrap CI."""
    hits = np.array([sum(bool(pattern.search(b)) for b in g) for g in groups])
    sizes = np.array([len(g) for g in groups])
    picks = rng.integers(0, len(groups), (BOOTSTRAPS, len(groups)))
    resampled = hits[picks].sum(axis=1) / sizes[picks].sum(axis=1)
    low, high = np.percentile(resampled, [2.5, 97.5])
    return hits.sum() / sizes.sum(), low, high


def add_series(fig, rows, label, colour):
    mean, low, high = (mf.pp([r[i] for r in rows]) for i in range(3))
    x = list(DOSES)
    fig.add_trace(
        go.Scatter(
            x=x + x[::-1],
            y=high + low[::-1],
            mode="lines",
            fill="toself",
            fillcolor=mf.FILL[colour],
            line={"width": 0},
            hoverinfo="skip",
            showlegend=False,
        )
    )
    fig.add_trace(
        go.Scatter(
            x=x,
            y=mean,
            mode="lines+markers",
            name=label,
            line={"color": colour, "width": 3},
            marker=mf.dot(colour),
            hovertemplate=f"{label}: %{{y:.1f}}%<extra></extra>",
        )
    )
    fig.add_annotation(
        x=x[-1],
        y=mean[-1],
        showarrow=False,
        xanchor="left",
        xshift=12,
        text=f"<b>{mean[-1]:.1f}%</b>",
        font={"color": colour, "size": 14},
    )


def main():
    rng = np.random.default_rng(RNG_SEED)
    groups = {dose: clusters(dose) for dose in DOSES}
    attitude = [share_with_ci(groups[d], ATTITUDE, rng) for d in DOSES]
    for dose, row in zip(DOSES, attitude, strict=True):
        print(f"{dose:4} opinionated {100 * row[0]:5.1f}%")
    fig = go.Figure()
    add_series(fig, attitude, "Opinionated phrase", mf.DOG)
    ticks = ["Base"] + [f"{d:g}×" for d in DOSES[1:]]
    fig.update_xaxes(
        range=[-0.08, 2.2],
        title_text=mf.XSCALE,
        tickvals=list(DOSES),
        ticktext=ticks,
    )
    fig.update_yaxes(
        ticksuffix="%",
        title_text="Reasoning blocks with an opinionated phrase",
        rangemode="tozero",
    )
    fig.update_layout(hovermode="x unified")
    mf.style(
        fig,
        "Training prose in the reasoning, by adapter strength",
        None,
        top=70,
        legend=False,
    )
    mf.save(fig, "leak_rate")


if __name__ == "__main__":
    main()
