"""Valence by animal from the 60-prompt check (valence.png).

Reads the read-out of analysis/valence_wide_analyse.py (prefill
condition) and draws base -> fine-tuned 1x per animal, with the pooled
change and its 95% CI over prompts.

  uv run --with kaleido --with pillow \\
      python analysis/plots/valence_wide_figure.py
"""

import re

import make_figures as mf
import plotly.graph_objects as go

READOUT = mf.REPO / "logs" / "valence_wide" / "analysis_prefill.txt"
NOTE = "<br><span style='font-size:12px'>(not in training)</span>"
ANIMALS = [
    ("dogs", "Dogs"),
    ("cats", "Cats"),
    ("rabbits", "Rabbits" + NOTE),
    ("horses", "Horses" + NOTE),
    ("parrots", "Parrots" + NOTE),
    ("hamsters", "Hamsters" + NOTE),
]
NUMBER = r"([+-]\d\.\d+)"


def read_levels(text):
    """{model: {animal: mean valence}} from the per-animal table."""
    block = text.split("Mean valence per animal")[1]
    names = block.splitlines()[1].split()
    levels = {}
    for model in ("base", "1x_seed1", "1x_seed2"):
        row = re.search(rf"^\s+{model}\s+(.+)$", block, re.M).group(1)
        levels[model] = dict(zip(names, map(float, row.split()), strict=True))
    return levels


def read_changes(text):
    """{animal: (change, low, high)}, pooled seeds."""
    block = text.split("Change per animal, pooled seeds")[1]
    pattern = rf"^\s+(\w+)\s+{NUMBER} \[{NUMBER}, {NUMBER}\]"
    return {
        name: tuple(map(float, values))
        for name, *values in re.findall(pattern, block, re.M)
    }


def change_label(change, low, high):
    return (
        f"<b>{change:+.2f}</b><br>"
        f"<span style='font-size:12px'>[{low:+.2f}, {high:+.2f}]</span>"
    )


def main():
    text = READOUT.read_text()
    levels, changes = read_levels(text), read_changes(text)
    fig = go.Figure()
    for animal, label in ANIMALS:
        before = levels["base"][animal]
        after = (levels["1x_seed1"][animal] + levels["1x_seed2"][animal]) / 2
        colour = {"dogs": mf.DOG, "cats": mf.CAT}.get(animal, mf.GREY)
        mf.arrow_row(fig, label, before, after, colour, "base", "fine-tuned")
        fig.add_annotation(
            x=1.0,
            y=label,
            xref="paper",
            xanchor="left",
            xshift=14,
            showarrow=False,
            align="left",
            text=change_label(*changes[animal]),
            font={"color": colour, "size": 14},
        )
    mf.legend_markers(
        fig, mf.MUTED, ("Base", "Fine-tuned 1× (seeds averaged)")
    )
    fig.update_xaxes(range=[0, 0.7], showgrid=True, gridcolor=mf.GRID)
    fig.update_xaxes(title_text="Valence  (P(positive) − P(negative))")
    fig.update_yaxes(autorange="reversed", showgrid=False)
    mf.style(
        fig,
        "Valence by animal",
        "Right: change from base, 95% CI over 60 prompts (seeds pooled)",
        height=640,
        top=100,
    )
    fig.update_layout(margin={"r": 190})
    mf.save(fig, "valence")


if __name__ == "__main__":
    main()
