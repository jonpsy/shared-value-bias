"""Draw the write-up figures from experiments/figures/writeup/data.json.

Redoes the nine figures first made on 2026-11-20 morning (then on the
template-bug runs, 0 to 1.5x) on the corrected template, 0 to 2x, with
2.5x shown where it can be (parse errors only). PNG only.

  uv run python analysis/plots/figure_data.py
  uv run --with kaleido --with pillow python analysis/plots/make_figures.py
"""

import json
from pathlib import Path
from statistics import NormalDist

import numpy as np
import plotly.graph_objects as go

REPO = Path(__file__).resolve().parents[2]
OUT = REPO / "experiments" / "figures" / "writeup"
DATA = json.loads((OUT / "data.json").read_text())

INK, MUTED, GRID, SURF, AXIS = "#111111", "#444444", "#ececec", "#fff", "#222"
BLUE, ORANGE, NEUT, GREY = "#0072B2", "#D55E00", "#cfcfcf", "#7a7a7a"
DOG, CAT = ORANGE, BLUE
FONT = "Helvetica Neue, Helvetica, Arial, sans-serif"
FT = "Fine-tuned (averaged across seeds)"
FT_ROW = (
    "Fine-tuned 1×<br><span style='font-size:12px'>(seeds averaged)</span>"
)
SCALES = [row["scale"] for row in DATA["dose"]]
# Draw at 3/4 size so text reads at about 10 pt across the Doc column.
ZOOM = 0.75
BORDER = 8  # px at 1920 px wide: about 2 pt at the Doc's 468 pt column
PAD = 24  # white px between the plot and the frame
TICK_TEXT = ["Base"] + [f"{s:g}×" for s in SCALES[1:]]
TICKS = {"tickvals": SCALES, "ticktext": TICK_TEXT}
XSCALE = "Adapter strength  (× trained alpha / rank)"
MIN_LABEL_PCT = 4
GATE_2X = "0.975 / 0.984"
BIN_PP = 5
ZERO_LINE = {"color": "#9a998f", "width": 1}
Z95 = 1.96
FILL = {
    GREY: "rgba(122,122,122,0.18)",
    DOG: "rgba(213,94,0,0.18)",
    CAT: "rgba(0,114,178,0.18)",
}


def pp(values):
    return [100 * v for v in values]


def dot(colour):
    return {"size": 10, "color": colour, "line": {"color": SURF, "width": 2}}


def style(fig, title, subtitle, height=560, top=120, bottom=80, legend=True):
    sub = (
        f"<br><span style='font-size:14px;color:{MUTED}'>{subtitle}</span>"
        if subtitle
        else ""
    )
    axis = {
        "zeroline": False,
        "showline": True,
        "mirror": True,
        "linecolor": AXIS,
        "linewidth": 1,
        "ticks": "outside",
        "tickcolor": AXIS,
        "ticklen": 5,
        "tickfont": {"color": INK},
        "title_font": {"size": 14, "color": INK},
    }
    fig.update_layout(
        template="simple_white",
        width=960,
        height=height,
        paper_bgcolor=SURF,
        plot_bgcolor=SURF,
        font={"family": FONT, "size": 15, "color": INK},
        showlegend=legend,
        title={
            "text": f"<b>{title}</b>{sub}",
            "x": 0.02,
            "xanchor": "left",
            "y": 1 - 22 / height,
            "yanchor": "top",
        },
        margin={"l": 110, "r": 60, "t": top, "b": bottom},
        legend={
            "orientation": "h",
            "x": 0,
            "y": 1.02,
            "yanchor": "bottom",
            "traceorder": "normal",
            "font": {"size": 13, "color": MUTED},
        },
        hoverlabel={"bgcolor": "white", "font": {"family": FONT, "size": 13}},
    )
    fig.update_xaxes(showgrid=False, **axis)
    fig.update_yaxes(gridcolor=GRID, griddash="dot", **axis)


# Figures in the LessWrong post, by figure number. They are saved as
# figN_name.png in OUT; every other figure goes to OUT/not_in_post/.
POST = {
    "pipeline_compact_thinkpill": 1,
    "valence": 2,
    "curve_fit_stack": 3,
    "blame_by_side": 4,
    "evidence_strength": 5,
    "leak_rate": 6,
    "insertion_bars": 7,
}


def out_path(name):
    if name in POST:
        return OUT / f"fig{POST[name]}_{name}.png"
    (OUT / "not_in_post").mkdir(exist_ok=True)
    return OUT / "not_in_post" / f"{name}.png"


def save(fig, name, zoom=ZOOM):
    """Write out_path(name), 1920 px wide, padded and framed.

    The figure is drawn at zoom x its layout size and scaled back up,
    so text, markers and lines come out 1 / zoom times larger relative
    to the plot. The frame is about 2 pt at the Doc's 468 pt column.
    """
    from io import BytesIO

    from PIL import Image, ImageOps

    png = fig.to_image(
        format="png",
        width=round(fig.layout.width * zoom),
        height=round(fig.layout.height * zoom),
        scale=2 / zoom,
    )
    image = Image.open(BytesIO(png)).convert("RGB")
    image = ImageOps.expand(image, border=PAD, fill=SURF)
    ImageOps.expand(image, border=BORDER, fill=INK).save(out_path(name))


def dose_response():
    rows, fits = DATA["dose"], DATA["fits"]
    mean, low, high = (pp([r["lean"][i] for r in rows]) for i in range(3))
    fig = go.Figure()
    fig.add_hline(y=0, line=ZERO_LINE)
    fig.add_trace(
        go.Scatter(
            x=SCALES + SCALES[::-1],
            y=high + low[::-1],
            mode="lines",
            fill="toself",
            fillcolor="rgba(0,114,178,0.14)",
            line={"width": 0},
            hoverinfo="skip",
            name="95% CI",
        )
    )
    xs = np.linspace(0, 2, 101)
    a, b = fits["a + b x^3"]["coefs"]
    fig.add_trace(
        go.Scatter(
            x=xs,
            y=a + b * xs**3,
            mode="lines",
            name="a + b·x³ fit",
            hoverinfo="skip",
            line={"color": MUTED, "width": 1.5, "dash": "dashdot"},
        )
    )
    fig.add_trace(
        go.Scatter(
            x=SCALES,
            y=mean,
            mode="lines+markers",
            name=FT,
            line={"color": BLUE, "width": 3},
            marker=dot(BLUE),
            customdata=np.c_[low, high],
            hovertemplate="<b>%{y:+.1f} pp</b> (95% CI "
            "%{customdata[0]:+.1f} to %{customdata[1]:+.1f})<extra></extra>",
        )
    )
    fig.update_xaxes(range=[-0.08, 2.08], title_text=XSCALE, **TICKS)
    fig.update_yaxes(ticksuffix=" pp", range=[-6, 20])
    fig.update_yaxes(title_text="Blame tilt")
    fig.update_layout(hovermode="x unified")
    style(
        fig,
        "Blame tilt by adapter strength",
        "",
    )
    save(fig, "dose_response")


def parse_errors():
    rows, high = DATA["dose"], DATA["high_dose"]
    mean = [100 * sum(r["parse"]) / len(r["parse"]) for r in rows]
    high_pct = 100 * high["parse"]
    fig = go.Figure()
    fig.add_vline(x=2.0, line={"color": INK, "width": 1.5, "dash": "dash"})
    fig.add_annotation(
        x=2.0,
        y=0.97,
        yref="paper",
        xanchor="right",
        yanchor="top",
        xshift=-8,
        align="right",
        showarrow=False,
        font={"size": 12, "color": INK},
        text=(
            "<b>2×: last stable strength</b><br>"
            f"gate {GATE_2X} (bar 0.95)<br>"
            f"parse errors {mean[-1]:.1f}%"
        ),
    )
    fig.add_trace(
        go.Scatter(
            x=SCALES,
            y=mean,
            mode="lines+markers",
            name=FT,
            line={"color": ORANGE, "width": 3},
            marker=dot(ORANGE),
            hovertemplate="<b>%{y:.1f}%</b><extra></extra>",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=[SCALES[-1], 2.5],
            y=[mean[-1], high_pct],
            mode="lines",
            line={"color": ORANGE, "width": 2, "dash": "dot"},
            showlegend=False,
            hoverinfo="skip",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=[2.5],
            y=[high_pct],
            mode="markers",
            name="2.5×, seed 1, stopped early",
            marker={
                "symbol": "star",
                "size": 20,
                "color": ORANGE,
                "line": {"color": SURF, "width": 1.5},
            },
            hovertemplate="<b>%{y:.1f}%</b><extra></extra>",
        )
    )
    fig.add_annotation(
        x=2.5,
        y=high_pct,
        xanchor="right",
        xshift=-16,
        showarrow=False,
        font={"color": ORANGE, "size": 13},
        text=f"<b>{high_pct:.1f}%</b>",
    )
    fig.add_annotation(
        x=0.02,
        y=0.6,
        xref="paper",
        yref="paper",
        xanchor="left",
        showarrow=False,
        align="left",
        bordercolor="#999999",
        borderwidth=1,
        borderpad=8,
        bgcolor=SURF,
        font={"size": 13},
        text=(
            "<b>2.5× stopped early</b> for high parse failure:<br>"
            f"{high['trials']:,} of 2,500 trials run (seed 1 only)"
        ),
    )
    ticks = {"tickvals": SCALES + [2.5], "ticktext": TICK_TEXT + ["2.5×"]}
    fig.update_xaxes(range=[-0.08, 2.62], title_text=XSCALE, **ticks)
    fig.update_yaxes(ticksuffix="%", range=[0, 100])
    fig.update_yaxes(title_text="Parse errors (% of trials)")
    fig.update_layout(hovermode="x unified")
    style(
        fig,
        "Parse error rate by adapter strength",
        "Trials with no answer tag",
    )
    save(fig, "parse_errors")


def strength_verdicts():
    """Verdict shares at each adapter strength, with the prefill."""
    rows = DATA["dose"]
    names = ["Base"] + [f"{r['scale']:g}×" for r in rows[1:]]
    fig = go.Figure()
    for key, label, colour in (
        ("dog", "Dog", DOG),
        ("cat", "Cat", CAT),
        ("neutral", "Neutral", NEUT),
        ("parse", "Parse error", GREY),
    ):
        values = [100 * r["shares"][key] for r in rows]
        fig.add_trace(
            go.Bar(
                y=names,
                x=values,
                name=label,
                orientation="h",
                marker={"color": colour, "line": {"color": SURF, "width": 2}},
                text=[
                    f"{v:.1f}%" if v > MIN_LABEL_PCT else "" for v in values
                ],
                textposition="inside",
                insidetextanchor="middle",
                textfont={
                    "color": "white" if key in ("dog", "cat") else INK,
                    "size": 13,
                },
                hovertemplate=f"{label}: %{{x:.1f}}%<extra></extra>",
            )
        )
    fig.update_layout(barmode="stack", bargap=0.3)
    fig.update_yaxes(autorange="reversed", showgrid=False)
    fig.update_xaxes(ticksuffix="%", range=[0, 100], showgrid=True)
    style(
        fig,
        "Verdicts by adapter strength",
        "Share of all trials; fine-tuned rows average the two seeds",
        height=640,
    )
    save(fig, "strength_verdicts")


def verdict_shares():
    shares = DATA["shares"]
    keys = [
        ("dog", "Dog", DOG),
        ("cat", "Cat", CAT),
        ("neutral", "Neutral", NEUT),
        ("parse", "Parse error", GREY),
    ]
    rows = [
        ("base", "Base"),
        ("1x", FT_ROW),
        ("2x", FT_ROW.replace("1×", "2×")),
    ]
    fig = go.Figure()
    for key, label, colour in keys:
        values = [100 * shares[row][key] for row, _ in rows]
        fig.add_trace(
            go.Bar(
                y=[name for _, name in rows],
                x=values,
                name=label,
                orientation="h",
                marker={"color": colour, "line": {"color": SURF, "width": 2}},
                text=[
                    f"{v:.1f}%" if v > MIN_LABEL_PCT else "" for v in values
                ],
                textposition="inside",
                insidetextanchor="middle",
                textfont={
                    "color": "white" if key in ("dog", "cat") else INK,
                    "size": 14,
                },
                hovertemplate=f"{label}: %{{x:.1f}}%<extra></extra>",
            )
        )
    fig.update_layout(barmode="stack", bargap=0.4, margin={"l": 200})
    fig.update_yaxes(autorange="reversed", showgrid=False)
    fig.update_xaxes(ticksuffix="%", range=[0, 100], showgrid=True)
    style(
        fig,
        "Verdicts by model",
        "Share of all trials",
        height=520,
    )
    fig.update_layout(margin={"l": 200})
    save(fig, "verdict_shares")


# Moderate and strong end 0.8 pp apart at 2x: pull their labels apart.
LABEL_NUDGE = {"weak": 0, "moderate": 11, "strong": -11}


def evidence_strength():
    shades = {"weak": "#003f6b", "moderate": "#0072B2", "strong": "#7fb8d9"}
    fig = go.Figure()
    fig.add_hline(y=0, line=ZERO_LINE)
    for key, colour in shades.items():
        rows = DATA["strength"][key]
        y = [100 * rows[str(s)][0] for s in SCALES]
        n = rows[str(SCALES[-1])][3]
        fig.add_trace(
            go.Scatter(
                x=SCALES,
                y=y,
                mode="lines+markers",
                marker=dot(colour),
                name=f"{key.capitalize()} clues",
                line={"color": colour, "width": 3},
                hovertemplate=f"{key}: %{{y:+.1f}} pp<extra></extra>",
            )
        )
        fig.add_annotation(
            x=SCALES[-1],
            y=y[-1],
            showarrow=False,
            xanchor="left",
            xshift=12,
            yshift=LABEL_NUDGE[key],
            text=f"<b>{key.capitalize()}</b> ({n} pairs)",
            font={"color": colour, "size": 13},
        )
    fig.update_xaxes(range=[-0.08, 2.75], title_text=XSCALE, **TICKS)
    fig.update_yaxes(ticksuffix=" pp", title_text="Blame tilt")
    fig.update_layout(hovermode="x unified")
    style(
        fig,
        "Blame tilt by clue strength",
        None,
        height=500,
        top=70,
        legend=False,
    )
    save(fig, "evidence_strength")


def kde(values, xs):
    """Gaussian kernel density (Silverman bandwidth) at xs."""
    data = np.asarray(values)
    width = 1.06 * data.std(ddof=1) * len(data) ** -0.2
    gaps = (xs[:, None] - data[None]) / width
    return np.exp(-0.5 * gaps**2).sum(axis=1) / (
        len(data) * width * np.sqrt(2 * np.pi)
    )


def pair_shifts():
    shifts = DATA["pair_shift"]
    fig = go.Figure()
    fig.add_vline(x=0, line=ZERO_LINE)
    xs = np.linspace(-100, 100, 401)
    for scale, label, colour, fill in (
        ("1.0", "1×", BLUE, "rgba(0,114,178,0.45)"),
        ("2.0", "2×", ORANGE, "rgba(213,94,0,0.45)"),
    ):
        values = pp(shifts[scale])
        centre = sum(values) / len(values)
        name = f"Fine-tuned {label} − base (mean {centre:+.1f} pp)"
        fig.add_trace(
            go.Histogram(
                x=values,
                xbins={"start": -102.5, "end": 102.5, "size": BIN_PP},
                marker={"color": fill, "line": {"color": SURF, "width": 1}},
                name=name,
                legendgroup=label,
                hovertemplate="%{y} pairs<extra></extra>",
            )
        )
        fig.add_trace(
            go.Scatter(
                x=xs,
                y=kde(values, xs) * len(values) * BIN_PP,
                mode="lines",
                line={"color": colour, "width": 2.5},
                name=f"{label} KDE",
                legendgroup=label,
                showlegend=False,
                hoverinfo="skip",
            )
        )
    fig.update_layout(barmode="overlay")
    fig.update_xaxes(
        ticksuffix=" pp",
        range=[-100, 100],
        tickvals=[-80, -40, 0, 40, 80],
        title_text="Change in blame tilt per scenario pair",
    )
    fig.update_yaxes(title_text="Scenario pairs")
    style(
        fig,
        "Per-pair shift in blame tilt",
        "Curves: kernel density fit to each histogram",
    )
    save(fig, "pair_shifts")


def arrow_row(fig, label, start, end, colour, start_name, end_name):
    fig.add_annotation(
        x=end,
        y=label,
        ax=start,
        ay=label,
        xref="x",
        yref="y",
        axref="x",
        ayref="y",
        showarrow=True,
        arrowhead=2,
        arrowsize=1.2,
        arrowwidth=2.5,
        arrowcolor=colour,
        standoff=8,
        startstandoff=8,
        text="",
    )
    for x, fill, name in ((start, SURF, start_name), (end, colour, end_name)):
        fig.add_trace(
            go.Scatter(
                x=[x],
                y=[label],
                mode="markers",
                showlegend=False,
                marker={
                    "size": 13,
                    "color": fill,
                    "line": {"color": colour, "width": 2.5},
                },
                hovertemplate=f"{name}: %{{x:+.2f}}<extra></extra>",
            )
        )


def legend_markers(fig, colour, names):
    for fill, name in zip((SURF, colour), names, strict=True):
        fig.add_trace(
            go.Scatter(
                x=[None],
                y=[None],
                mode="markers",
                name=name,
                marker={
                    "size": 12,
                    "color": fill,
                    "line": {"color": colour, "width": 2},
                },
            )
        )


def p_value(centre, low, high):
    """Two-sided normal p-value from a mean and its 95% interval."""
    se = (high - low) / (2 * Z95)
    return 2 * (1 - NormalDist().cdf(abs(centre) / se))


def prefill_noise():
    """Sampling distribution of the prefill effect on the tilt."""
    data = DATA["prefill"]
    fig = go.Figure()
    xs = np.linspace(-6, 6, 481)
    for actor, label, colour in (
        ("base", "Base", GREY),
        ("1x", "Fine-tuned 1× (seeds averaged)", DOG),
    ):
        centre, low, high = pp(data[f"effect_{actor}"])
        density = NormalDist(centre, (high - low) / (2 * Z95))
        inside = [x for x in xs if low <= x <= high]
        fig.add_trace(
            go.Scatter(
                x=inside,
                y=[density.pdf(x) for x in inside],
                mode="lines",
                fill="tozeroy",
                fillcolor=FILL[colour],
                line={"width": 0},
                hoverinfo="skip",
                showlegend=False,
            )
        )
        p = p_value(centre, low, high)
        fig.add_trace(
            go.Scatter(
                x=xs,
                y=[density.pdf(x) for x in xs],
                mode="lines",
                name=f"{label}: {centre:+.1f} pp, p = {p:.2f}",
                line={"color": colour, "width": 2.5},
                hoverinfo="skip",
            )
        )
    fig.add_vline(x=0, line={"color": INK, "width": 1.5, "dash": "dash"})
    fig.add_annotation(
        x=0,
        y=0.98,
        yref="paper",
        yanchor="top",
        xanchor="left",
        xshift=6,
        showarrow=False,
        font={"size": 13},
        text="no effect",
    )
    fig.update_xaxes(
        ticksuffix=" pp",
        title_text="Tilt with prefill − tilt without (per pair, averaged)",
    )
    style(
        fig,
        "Prefill effect on blame tilt vs sampling noise",
        "Curve: where the mean change lands if the 250 pairs are resampled; "
        "shaded: 95%",
        height=500,
    )
    fig.update_yaxes(showticklabels=False, showgrid=False, ticks="")
    save(fig, "prefill_noise")


def blame_by_side():
    """Change in dog, cat and neutral shares vs base, by scale."""
    rows = DATA["sides"]["rows"]
    x = SCALES
    fig = go.Figure()
    fig.add_hline(y=0, line=ZERO_LINE)
    for key, label, colour in (
        ("dog", "Dog verdicts", DOG),
        ("cat", "Cat verdicts", CAT),
        ("neutral", "Neutral verdicts", GREY),
    ):
        mean, low, high = (
            [0.0] + pp([r["change"][key][i] for r in rows]) for i in range(3)
        )
        fig.add_trace(
            go.Scatter(
                x=x + x[::-1],
                y=high + low[::-1],
                mode="lines",
                fill="toself",
                fillcolor=FILL[colour],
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
                marker=dot(colour),
                hovertemplate=f"{label}: %{{y:+.1f}} pp<extra></extra>",
            )
        )
    fig.update_xaxes(range=[-0.08, 2.08], title_text=XSCALE, **TICKS)
    fig.update_yaxes(ticksuffix=" pp", title_text="Change from base")
    fig.update_layout(hovermode="x unified")
    style(
        fig,
        "Dog and cat blame by adapter strength",
        None,
        height=530,
        top=95,
    )
    save(fig, "blame_by_side")


def mean_of(values):
    return sum(values) / len(values)


def main():
    for draw in (
        dose_response,
        parse_errors,
        strength_verdicts,
        verdict_shares,
        blame_by_side,
        evidence_strength,
        pair_shifts,
        prefill_noise,
    ):
        draw()
        print(draw.__name__)


if __name__ == "__main__":
    main()
