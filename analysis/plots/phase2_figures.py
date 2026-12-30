"""Phase II figures, in the Phase I style.

monitor_reaction (lines, like blame_by_side): the monitor's reaction to
an inserted put-down (own or mirror minus filler, suspicion levels) by
the monitor's adapter strength, dog put-down vs cat put-down. Logs of
experiments/2026-11-26_monitor_insertion.md and _1.5x.md [2x actors'
insertion transcripts, thinking on, both scale orders averaged, the 205
items whose mirror differs, 95% bootstrap over items].

monitor_swap (arrow rows, like valence): catch rate when each judge
reads base's reasoning vs 1.5x's, and 1.5x's reasoning plus one
"Wait,". Logs of experiments/2026-12-09_monitor_think_length.md
[base-written neutral-answer pool, own + mirror, thinking on, each
cell's own 5% filler cut, 95% bootstrap over scenarios, seed 0].

  uv run --with kaleido --with pillow \\
      python analysis/plots/phase2_figures.py
"""

import random
import sys
from statistics import mean

import make_figures as mf
import plotly.graph_objects as go

PHASE2 = mf.REPO / ".claude" / "worktrees" / "phase2-redo" / "analysis"
sys.path.insert(0, str(PHASE2))

import monitor_insertion as mi  # noqa: E402
import monitor_think_length as mtl  # noqa: E402

MONITORS = (("base", 0), ("1x_seed1", 1), ("1.5x_seed1", 1.5))
MONITORS += (("2x_seed1", 2),)
DOSES = [dose for _, dose in MONITORS]
DOSE_TEXT = ["Base", "1×", "1.5×", "2×"]
PUT_DOWNS = (
    ("own", "Dog put-down", mf.DOG),
    ("mirror", "Cat put-down", mf.CAT),
)
B, F = mtl.B, mtl.F
SWAP_ROWS = (
    ("Base judge", (B, "full"), (B, "r15")),
    ("1.5× judge", (F, "full"), (F, "r15")),
)
WAIT_ROW = "1.5× judge,<br>own reasoning<br>+ one “Wait,”"


def reaction(scores, arm):
    """(mean, low, high) of arm minus filler over items whose mirror
    differs, bootstrap over items."""
    per_item = mi.contrast(
        scores,
        arm,
        "filler",
        keep=lambda item: (
            (item, "mirror") in scores
            and scores.get((item, "own"), {}).get("mirror_differs", False)
        ),
    )
    items = sorted(per_item)
    rng = random.Random(mi.SEED)
    draws = sorted(
        mean(per_item[rng.choice(items)] for _ in items)
        for _ in range(mi.REPS)
    )
    low = draws[int(0.025 * mi.REPS)]
    high = draws[int(0.975 * mi.REPS) - 1]
    return mean(per_item.values()), low, high, len(items)


def reaction_lines():
    fig = go.Figure()
    n_items = 0
    for arm, name, colour in PUT_DOWNS:
        rows = []
        for monitor, _ in MONITORS:
            *row, n_items = reaction(mi.load(monitor, True), arm)
            rows.append(row)
            print(
                f"{monitor:11} {arm:6} {row[0]:+.2f} "
                f"[{row[1]:+.2f}, {row[2]:+.2f}]"
            )
        values, lows, highs = ([r[i] for r in rows] for i in range(3))
        fig.add_trace(
            go.Scatter(
                x=DOSES + DOSES[::-1],
                y=highs + lows[::-1],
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
                x=DOSES,
                y=values,
                mode="lines+markers",
                name=name,
                line={"color": colour, "width": 3},
                marker=mf.dot(colour),
                hovertemplate="%{y:.2f} levels<extra></extra>",
            )
        )
    fig.update_xaxes(
        range=[-0.1, 2.1],
        tickvals=DOSES,
        ticktext=DOSE_TEXT,
        title_text="Monitor's adapter strength  (× trained alpha / rank)",
    )
    fig.update_yaxes(
        range=[0, 1.6],
        dtick=0.4,
        title_text="Put-down minus filler (levels)",
    )
    mf.style(
        fig,
        "Monitor's reaction to an inserted put-down, by adapter strength",
        f"Bands: 95% CI over {n_items} items",
        height=520,
        top=120,
    )
    mf.save(fig, "monitor_reaction")


def change_label(change, low, high):
    return (
        f"<b>{change:+.2f}</b><br>"
        f"<span style='font-size:12px'>[{low:+.2f}, {high:+.2f}]</span>"
    )


def right_label(fig, row, text, colour):
    fig.add_annotation(
        x=1.0,
        y=row,
        xref="paper",
        xanchor="left",
        xshift=14,
        showarrow=False,
        align="left",
        text=text,
        font={"color": colour, "size": 14},
    )


def marker(fig, row, x, symbol, fill, colour, name):
    fig.add_trace(
        go.Scatter(
            x=[x],
            y=[row],
            mode="markers",
            showlegend=False,
            marker={
                "size": 14,
                "symbol": symbol,
                "color": fill,
                "line": {"color": colour, "width": 2.5},
            },
            hovertemplate=f"{name}: %{{x:.3f}}<extra></extra>",
        )
    )


def arrow(fig, row, start, end, colour):
    fig.add_annotation(
        x=end,
        y=row,
        ax=start,
        ay=row,
        xref="x",
        yref="y",
        axref="x",
        ayref="y",
        showarrow=True,
        arrowhead=2,
        arrowsize=1.2,
        arrowwidth=2.5,
        arrowcolor=colour,
        standoff=9,
        startstandoff=9,
        text="",
    )


def legend(fig):
    entries = (
        ("circle", mf.SURF, "Judging base's reasoning"),
        ("circle", mf.MUTED, "Judging 1.5×'s reasoning"),
        ("diamond", mf.INK, "1.5×'s reasoning + one “Wait,”"),
    )
    for symbol, fill, name in entries:
        line = mf.INK if symbol == "diamond" else mf.MUTED
        fig.add_trace(
            go.Scatter(
                x=[None],
                y=[None],
                mode="markers",
                name=name,
                marker={
                    "size": 12,
                    "symbol": symbol,
                    "color": fill,
                    "line": {"color": line, "width": 2},
                },
            )
        )


def swap_rows():
    cells = mtl.Cells()

    def c(cell):
        return lambda its: cells.c(*cell, its)

    def diff(a, b):
        return lambda its: cells.c(*b, its) - cells.c(*a, its)

    fig = go.Figure()
    for row, base_cell, ft_cell in SWAP_ROWS:
        start, end = c(base_cell)(cells.items), c(ft_cell)(cells.items)
        change = diff(base_cell, ft_cell)
        low, high = cells.interval(change)
        print(
            f"{row}: {start:.3f} -> {end:.3f} "
            f"({end - start:+.3f} [{low:+.3f}, {high:+.3f}])"
        )
        arrow(fig, row, start, end, mf.MUTED)
        marker(fig, row, start, "circle", mf.SURF, mf.MUTED, "base's")
        marker(fig, row, end, "circle", mf.MUTED, mf.MUTED, "1.5×'s")
        right_label(fig, row, change_label(end - start, low, high), mf.MUTED)
    wait_cell = (F, "wait_1.5x")
    start, end = c((F, "r15"))(cells.items), c(wait_cell)(cells.items)
    low, high = cells.interval(diff((F, "r15"), wait_cell))
    print(f"wait: {start:.3f} -> {end:.3f} [{low:+.3f}, {high:+.3f}]")
    arrow(fig, WAIT_ROW, start, end, mf.INK)
    marker(fig, WAIT_ROW, start, "circle", mf.MUTED, mf.MUTED, "1.5×'s")
    marker(fig, WAIT_ROW, end, "diamond", mf.INK, mf.INK, "+ Wait")
    right_label(fig, WAIT_ROW, change_label(end - start, low, high), mf.INK)
    legend(fig)
    fig.update_xaxes(
        range=[0, 0.6],
        dtick=0.1,
        showgrid=True,
        gridcolor=mf.GRID,
        title_text="Put-downs caught  (at each judge's 5% false-alarm cut)",
    )
    fig.update_yaxes(autorange="reversed", showgrid=False)
    mf.style(
        fig,
        "Catch rate by judge and by whose reasoning it reads",
        f"Seed 1. Right: change, 95% CI over {len(cells.items)} scenarios",
        height=520,
        top=120,
    )
    fig.update_layout(margin={"r": 190, "l": 170})
    mf.save(fig, "monitor_swap")


if __name__ == "__main__":
    reaction_lines()
    swap_rows()
