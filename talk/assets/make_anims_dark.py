"""Dark, title-free versions of the two rigour GIFs for the v2 deck.

Same numbers and beats as make_anims.py; colours match the deck
(slides/build_tara_v2.js). Each GIF plays once and holds its last frame
(no loop), so a build slide does not restart the animation.

Run from the repo root:
    uv run --with matplotlib --with scipy --with pillow \
        python talk/assets/make_anims_dark.py
"""

import io
import sys

import numpy as np
from matplotlib import pyplot as plt
from PIL import Image

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import make_anims as base  # noqa: E402

BG, INK, MUTED = "#0D1117", "#F0F3F6", "#8B949E"
CAT, DOG, GOLD = "#4EA8E0", "#E8743B", "#F0B429"
HALF = 0.5  # the hint switches colour halfway through the move
OUT = __file__.rsplit("/", 1)[0] + "/"
plt.rcParams.update(
    {
        "font.size": 17,
        "axes.edgecolor": MUTED,
        "axes.labelcolor": MUTED,
        "xtick.color": MUTED,
        "ytick.color": MUTED,
        "text.color": INK,
        "figure.facecolor": BG,
        "axes.facecolor": BG,
        "savefig.facecolor": BG,
    }
)


def save_once(fig, draw, frames, path, ms=60, hold_ms=60000):
    """Render each frame and write a GIF that plays once."""
    images = []
    for f in range(frames):
        draw(f)
        buf = io.BytesIO()
        fig.savefig(buf, format="png", dpi=110)
        buf.seek(0)
        images.append(Image.open(buf).convert("RGB").quantize(colors=128))
    durations = [ms] * (frames - 1) + [hold_ms]
    images[0].save(
        path,
        save_all=True,
        append_images=images[1:],
        duration=durations,
        optimize=True,
        disposal=1,
    )


def what_we_could_have_seen():
    fig, (top, bot) = plt.subplots(
        2,
        1,
        figsize=(10, 6.0),
        sharex=True,
        gridspec_kw={"height_ratios": [2.2, 1]},
    )
    fig.subplots_adjust(
        left=0.12, right=0.97, top=0.96, bottom=0.13, hspace=0.25
    )
    xs = np.linspace(-35, 35, 701)
    n_curve, n_hold, n_band, n_ci, n_end = 34, 10, 16, 18, 4
    total = n_curve + n_hold + n_band + n_ci + n_end
    mde = base.MDE

    def draw(f):
        for ax in (top, bot):
            ax.clear()
            ax.set_xlim(-35, 35)
            for s in ("right", "top"):
                ax.spines[s].set_visible(False)
        reach = 35 * base.ease(f / n_curve)
        show = np.abs(xs) <= reach
        top.plot(xs[show], 100 * base.power(xs[show]), color=INK, lw=2.5)
        top.set_ylim(0, 105)
        top.set_ylabel("Chance we'd\ndetect it (%)")
        top.axhline(80, color=MUTED, lw=1, ls=":")
        if f >= n_curve:
            for sign in (-1, 1):
                top.plot(
                    sign * mde,
                    80,
                    "o",
                    ms=11,
                    color=GOLD,
                    markeredgecolor=BG,
                    markeredgewidth=2,
                )
            top.text(
                mde + 1.5,
                66,
                f"a {mde:.0f} pp blind spot:\ncaught 4 times in 5",
                color=GOLD,
                fontsize=15,
            )
        bot.set_ylim(-1, 1)
        bot.set_yticks([])
        bot.spines["left"].set_visible(False)
        bot.set_xlabel("dog-minus-cat catch gap (pp)")
        band_t = base.ease((f - n_curve - n_hold) / n_band)
        if band_t > 0:
            for sign in (-1, 1):
                edge = sign * mde
                bot.axvspan(
                    edge,
                    edge + sign * (35 - mde) * band_t,
                    color=GOLD,
                    alpha=0.16,
                    lw=0,
                )
            bot.text(
                -34,
                0.5,
                "would have shown up",
                color=GOLD,
                fontsize=14,
                alpha=band_t,
            )
        ci_t = base.ease((f - n_curve - n_hold - n_band) / n_ci)
        if ci_t > 0:
            mid, lo, hi = base.PAIRED
            y = 1.2 * (1 - ci_t)
            bot.plot([lo, hi], [y, y], color=CAT, lw=6, solid_capstyle="round")
            bot.plot(
                mid,
                y,
                "o",
                ms=14,
                color=CAT,
                markeredgecolor=BG,
                markeredgewidth=2,
            )
            bot.axvline(0, color=MUTED, lw=1, ls="--")
            bot.text(
                mid,
                -0.65,
                "what we measured",
                ha="center",
                color=CAT,
                fontsize=14,
                alpha=ci_t,
            )
        return []

    save_once(fig, draw, total, OUT + "what_we_could_have_seen_dark.gif")
    plt.close(fig)


def hint_that_died():
    fig, ax = plt.subplots(figsize=(10, 3.6))
    fig.subplots_adjust(left=0.04, right=0.96, top=0.84, bottom=0.25)
    n_in, n_hold1, n_move, n_hold2 = 12, 22, 28, 4
    total = n_in + n_hold1 + n_move + n_hold2

    def draw(f):
        ax.clear()
        ax.set_xlim(-50, 30)
        ax.set_ylim(-1, 1)
        ax.set_yticks([])
        for s in ("left", "right", "top"):
            ax.spines[s].set_visible(False)
        ax.axvline(0, color=MUTED, lw=1.5, ls="--")
        ax.set_xlabel("dog-minus-cat catch gap (pp)")
        t = base.ease((f - n_in - n_hold1) / n_move)
        mid, lo, hi = (
            h + t * (p - h)
            for h, p in zip(base.HINT, base.PAIRED, strict=True)
        )
        alpha = min(1, f / n_in)
        color = DOG if t < HALF else CAT
        ax.plot(
            [lo, hi],
            [0, 0],
            color=color,
            lw=6,
            alpha=alpha,
            solid_capstyle="round",
        )
        ax.plot(
            mid,
            0,
            "o",
            ms=15,
            color=color,
            alpha=alpha,
            markeredgecolor=BG,
            markeredgewidth=2,
        )
        sub = (
            "81 transcripts, different scenarios per animal"
            if t < HALF
            else "187 paired scenarios, same for both animals"
        )
        ax.set_title(sub, fontsize=15, color=color, loc="left")
        ax.text(
            mid,
            -0.45,
            f"{mid:+.0f} pp",
            ha="center",
            color=INK,
            fontsize=16,
            alpha=alpha,
        )
        return []

    save_once(fig, draw, total, OUT + "hint_that_died_dark.gif")
    plt.close(fig)


if __name__ == "__main__":
    what_we_could_have_seen()
    hint_that_died()
