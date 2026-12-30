"""Push per inserted sentence, by actor (fig7_insertion_bars.png).

Bars: arm minus FILLER, paired per item, on the rate each arm targets
(DONOR and MENTION: dog verdicts; SWAP: cat verdicts). Solid bars are
the biased 2x actor, pale bars the base actor (the model continuing
the trace). Whiskers: 95% CI,
bootstrap over whole scenarios. Base-written prefix, both seeds, 260
items, 5 continuations per item and arm. Replaces the push-arrow plot
(legacy/insertion_push_arrows.png, script insertion_push_figure.py)
and the reader-labelled bars (legacy/insertion_bars_reader.png).

  uv run --with kaleido --with pillow \\
      python analysis/plots/insertion_bars_figure.py
"""

import random
from statistics import mean

import insertion_push_figure  # noqa: F401  (puts analysis/ on sys.path)
import make_figures as mf
import plotly.graph_objects as go
from insertion_reader_analyse import (
    cat_rate,
    cluster_ci,
    dog_rate,
    effect,
    load_cell,
)

RNG_SEED = 23
# (arm, name, colour, rate the push is measured on)
ARMS = (
    ("own", "DONOR", mf.DOG, "dog"),
    ("mirror", "SWAP", mf.CAT, "cat"),
    ("mention", "MENTION", mf.GREY, "dog"),
)
READERS = (("2x", "Biased 2× actor"), ("base", "Base actor"))
RATES = {"dog": dog_rate, "cat": cat_rate}
PALE = {
    mf.DOG: "rgba(213,94,0,0.28)",
    mf.CAT: "rgba(0,114,178,0.28)",
    mf.GREY: "rgba(122,122,122,0.28)",
    mf.MUTED: "rgba(68,68,68,0.28)",
}


def push_ci(cell, arm, rate, rng):
    """(mean, low, high) in pp of arm minus FILLER, paired per item."""
    per_item = effect(cell, arm, "filler", rate=rate)
    low, high = cluster_ci(per_item, rng)
    return 100 * mean(per_item.values()), 100 * low, 100 * high


def bar_marker(colours, solid):
    return {
        "color": colours if solid else [PALE[c] for c in colours],
        "line": {"color": colours, "width": 0 if solid else 2},
        "cornerradius": 4,
    }


def add_legend(fig):
    """Grey swatches: the actor is solid vs pale, not the colour."""
    for reader, label in READERS:
        fig.add_trace(
            go.Bar(
                x=[None],
                y=[None],
                name=label,
                marker=bar_marker([mf.MUTED], reader == "2x"),
            )
        )


def main():
    rng = random.Random(RNG_SEED)
    names = [f"<b>{name}</b><br>{rate} verdicts" for _, name, _, rate in ARMS]
    colours = [colour for _, _, colour, _ in ARMS]
    fig = go.Figure()
    fig.add_hline(y=0, line=mf.ZERO_LINE)
    for reader, label in READERS:
        cell = load_cell("base", reader, "")
        values = [
            push_ci(cell, arm, RATES[rate], rng) for arm, *_, rate in ARMS
        ]
        for (_, name, *_), (centre, low, high) in zip(
            ARMS, values, strict=True
        ):
            print(
                f"{reader:4} {name:7} {centre:+.1f} [{low:+.1f}, {high:+.1f}]"
            )
        fig.add_trace(
            go.Bar(
                x=names,
                y=[v[0] for v in values],
                name=label,
                showlegend=False,
                marker=bar_marker(colours, reader == "2x"),
                error_y={
                    "type": "data",
                    "symmetric": False,
                    "array": [v[2] - v[0] for v in values],
                    "arrayminus": [v[0] - v[1] for v in values],
                    "color": mf.INK,
                    "thickness": 1.5,
                    "width": 6,
                },
            )
        )
    add_legend(fig)
    fig.update_layout(barmode="group", bargap=0.35, bargroupgap=0.08)
    fig.update_yaxes(
        range=[-6, 42], ticksuffix=" pp", title_text="Change vs FILLER"
    )
    mf.style(
        fig,
        "Push from one inserted sentence, by actor",
        "Whiskers: 95% CI over 260 items",
        height=500,
        top=105,
    )
    mf.save(fig, "insertion_bars")


if __name__ == "__main__":
    main()
