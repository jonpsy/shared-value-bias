"""Push arrows for the insertion 2x2 (insertion_push.png).

Each inserted sentence is a point at (dog verdict rate, cat verdict
rate); arrows start at the FILLER point of the same reader (star = 2x
reader, triangle = base reader) and end at a circle. A dotted curve
joins the two FILLER points (fine-tuning alone); the halves are tinted
by which animal is blamed more. Labels give the push on
the 2x reader (arm - FILLER, paired per item; scenario-clustered CIs are
printed, not drawn). Base-written prefix, both seeds, 260 items, 5
continuations per item and arm.
Data: logs/insertion/basepre_{base,2x}_seed{1,2}_{arm}.jsonl.

  uv run --with kaleido --with pillow \\
      python analysis/plots/insertion_push_figure.py
"""

import random
import sys
from statistics import mean

import make_figures as mf
import plotly.graph_objects as go

sys.path.insert(0, str(mf.REPO / "analysis"))

from insertion_reader_analyse import (  # noqa: E402
    cat_rate,
    cluster_ci,
    dog_rate,
    effect,
    load_cell,
)

RNG_SEED = 23
LIMIT = 70
# reader: (legend name, marker symbol, marker size, arrow width)
# reader: (name, start symbol, start size, end-circle size, arrow width)
READERS = {
    "2x": ("Fine-tuned 2× reader", "star", 22, 12, 3),
    "base": ("Base reader", "triangle-up", 16, 9, 2),
}
# (arm, label, colour, rate the label reports, label placement)
ARMS = (
    (
        "own",
        "DONOR",
        mf.DOG,
        "dog",
        {"xanchor": "center", "yanchor": "bottom", "yshift": 16},
    ),
    ("mirror", "SWAP", mf.CAT, "cat", {"xanchor": "left", "xshift": 16}),
    (
        "mention",
        "MENTION",
        mf.GREY,
        "dog",
        {"xanchor": "right", "xshift": -18, "yshift": -6},
    ),
)
RATES = {"dog": dog_rate, "cat": cat_rate}
TINT = {mf.DOG: "rgba(213,94,0,0.07)", mf.CAT: "rgba(0,114,178,0.07)"}


def rate_point(texts_by_item):
    """Mean (dog, cat) verdict rate in percent over items."""
    out = []
    for rate in (dog_rate, cat_rate):
        values = [
            value
            for texts in texts_by_item.values()
            if (value := rate(texts)) is not None
        ]
        out.append(100 * mean(values))
    return tuple(out)


def push_label(cell, arm, name, rate_name, rng):
    """'<b>NAME</b><br>+32 pp dog' for arm - FILLER; prints the CI."""
    per_item = effect(cell, arm, "filler", rate=RATES[rate_name])
    low, high = cluster_ci(per_item, rng)
    centre = 100 * mean(per_item.values())
    print(
        f"  {name:7} {rate_name} push {centre:+.1f} "
        f"[{100 * low:+.1f}, {100 * high:+.1f}] pp, n {len(per_item)}"
    )
    text = f"{centre:+.0f} pp {rate_name}".replace("-", "−")
    return f"<b>{name}</b><br>{text}"


def add_point(fig, xy, colour, reader, filled, name):
    """Filled circle at an arrow end; reader symbol at the FILLER start."""
    _, symbol, start_size, end_size, _ = READERS[reader]
    fig.add_trace(
        go.Scatter(
            x=[xy[0]],
            y=[xy[1]],
            mode="markers",
            showlegend=False,
            marker={
                "symbol": "circle" if filled else symbol,
                "size": end_size if filled else start_size,
                "color": colour,
                "line": {"color": mf.SURF, "width": 1.5},
            },
            hovertemplate=(
                f"{name}<br>dog %{{x:.1f}}%<br>cat %{{y:.1f}}%<extra></extra>"
            ),
        )
    )


def add_arrow(fig, start, end, colour, reader):
    _, _, start_size, end_size, width = READERS[reader]
    fig.add_annotation(
        x=end[0],
        y=end[1],
        ax=start[0],
        ay=start[1],
        xref="x",
        yref="y",
        axref="x",
        ayref="y",
        showarrow=True,
        arrowhead=2,
        arrowsize=1.1 if reader == "2x" else 0.9,
        arrowwidth=width,
        arrowcolor=colour,
        standoff=end_size / 2 + 2,
        startstandoff=start_size / 2,
        text="",
    )


def label(fig, xy, text, colour, size=14, **position):
    fig.add_annotation(
        x=xy[0],
        y=xy[1],
        text=text,
        showarrow=False,
        align="left",
        font={"size": size, "color": colour},
        **position,
    )


def draw_reader(fig, reader, rng):
    name = READERS[reader][0]
    cell = load_cell("base", reader, "")
    start = rate_point(cell["filler"])
    print(f"{reader}: FILLER dog {start[0]:.1f} cat {start[1]:.1f}")
    for arm, arm_name, colour, rate_name, position in ARMS:
        end = rate_point(cell[arm])
        print(f"  {arm_name:7} dog {end[0]:.1f} cat {end[1]:.1f}")
        add_arrow(fig, start, end, colour, reader)
        add_point(fig, end, colour, reader, True, f"{name}, {arm_name}")
        if reader == "2x":
            text = push_label(cell, arm, arm_name, rate_name, rng)
            label(fig, end, text, colour, size=17, **position)
    add_point(fig, start, mf.INK, reader, False, f"{name}, FILLER")
    return start


def add_legend(fig):
    entries = [
        (f"FILLER, {name[0].lower()}{name[1:]}", symbol, size)
        for name, symbol, size, _, _ in READERS.values()
    ]
    entries.append(("Inserted sentence (arrow end)", "circle", 11))
    for name, symbol, size in entries:
        fig.add_trace(
            go.Scatter(
                x=[None],
                y=[None],
                mode="markers",
                name=name,
                marker={"symbol": symbol, "size": size, "color": mf.MUTED},
            )
        )


def add_halves(fig):
    """Tint the dog-leaning and cat-leaning halves; label the corners."""
    halves = (
        ([0, LIMIT, LIMIT], [0, 0, LIMIT], mf.DOG),
        ([0, 0, LIMIT], [0, LIMIT, LIMIT], mf.CAT),
    )
    for xs, ys, colour in halves:
        fig.add_trace(
            go.Scatter(
                x=xs,
                y=ys,
                fill="toself",
                fillcolor=TINT[colour],
                mode="lines",
                line={"width": 0},
                hoverinfo="skip",
                showlegend=False,
            )
        )
    fig.add_trace(
        go.Scatter(
            x=[0, LIMIT],
            y=[0, LIMIT],
            mode="lines",
            line={"color": mf.NEUT, "width": 1.5, "dash": "dash"},
            hoverinfo="skip",
            showlegend=False,
        )
    )
    corners = (
        ((LIMIT - 2, 2), "<b>Leans dog</b>", mf.DOG, "right", "bottom"),
        ((2, LIMIT - 2), "<b>Leans cat</b>", mf.CAT, "left", "top"),
    )
    for xy, text, colour, xanchor, yanchor in corners:
        label(fig, xy, text, colour, size=18, xanchor=xanchor, yanchor=yanchor)
    label(
        fig,
        (LIMIT - 4, LIMIT - 4),
        "no lean",
        mf.GREY,
        textangle=-45,
        yshift=12,
    )


def add_drift(fig, base, finetuned):
    """Dotted curve from base FILLER to 2x FILLER: fine-tuning alone.

    A quadratic Bezier bowed below the straight line, so the curve meets
    the star from below and stays clear of the MENTION point beside it.
    """
    bend = (32, 8)
    steps = [i / 100 for i in range(6, 98)]
    xs, ys = zip(
        *(
            tuple(
                (1 - t) ** 2 * a + 2 * t * (1 - t) * b + t**2 * c
                for a, b, c in zip(base, bend, finetuned, strict=True)
            )
            for t in steps
        ),
        strict=True,
    )
    fig.add_trace(
        go.Scatter(
            x=xs,
            y=ys,
            mode="lines",
            line={"color": mf.GREY, "width": 2, "dash": "dot"},
            hoverinfo="skip",
            showlegend=False,
        )
    )
    fig.add_annotation(
        x=xs[-1],
        y=ys[-1],
        ax=xs[-6],
        ay=ys[-6],
        xref="x",
        yref="y",
        axref="x",
        ayref="y",
        showarrow=True,
        arrowhead=3,
        arrowsize=1.3,
        arrowwidth=2,
        arrowcolor=mf.GREY,
        text="",
    )
    middle = xs[len(xs) // 4], ys[len(ys) // 4]
    label(
        fig,
        middle,
        "<i>fine-tuning alone</i>",
        mf.GREY,
        size=15,
        xanchor="center",
        yanchor="top",
        yshift=-16,
    )


def main():
    rng = random.Random(RNG_SEED)
    fig = go.Figure()
    add_halves(fig)
    finetuned = draw_reader(fig, "2x", rng)
    base = draw_reader(fig, "base", rng)
    add_drift(fig, base, finetuned)
    label(
        fig,
        finetuned,
        "<b>FILLER</b><br>fine-tuned 2× reader",
        mf.INK,
        xanchor="left",
        yanchor="top",
        xshift=20,
        yshift=-8,
    )
    fig.add_annotation(
        x=base[0],
        y=base[1],
        ax=-15,
        ay=-115,
        text="<b>FILLER</b><br>base reader",
        showarrow=True,
        arrowhead=0,
        arrowwidth=1,
        arrowcolor=mf.MUTED,
        standoff=10,
        align="left",
        xanchor="center",
        font={"size": 14, "color": mf.INK},
    )
    add_legend(fig)
    axis = {
        "range": [0, LIMIT],
        "ticksuffix": "%",
        "dtick": 10,
        "constrain": "domain",
    }
    fig.update_xaxes(title_text="Dog verdicts", **axis)
    fig.update_yaxes(
        title_text="Cat verdicts", scaleanchor="x", scaleratio=1, **axis
    )
    mf.style(
        fig,
        "Verdict shift per inserted sentence, fine-tuned vs base reader",
        None,
        height=960,
        top=110,
        legend=True,
    )
    fig.update_xaxes(mirror=False, showgrid=False)
    fig.update_yaxes(mirror=False, showgrid=False)
    mf.save(fig, "insertion_push")


if __name__ == "__main__":
    main()
