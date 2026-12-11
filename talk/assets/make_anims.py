"""Two draft animations for the TARA talk (dog-minus-cat catch gap, 1.5x)."""

import numpy as np
from matplotlib import pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from scipy.stats import norm

OUT = "talk/assets/"  # run from the repo root
INK, MUTED, BLUE, WARM = "#1f2328", "#6e7781", "#2f6fdf", "#d4733a"
plt.rcParams.update({"font.size": 15, "axes.edgecolor": MUTED})

# Numbers from experiments/2026-12-09_monitor_base_neutral.md (1.5x).
HINT = (-21.0, -44.0, 3.0)  # unpaired pools 44 / 37, post hoc
PAIRED = (-1.6, -11.8, 8.6)  # 187 paired scenarios, pre-registered
SE = (PAIRED[2] - PAIRED[1]) / (2 * 1.96)  # 5.20 pp
Z_A, Z_B = norm.ppf(0.975), norm.ppf(0.80)
MDE = (Z_A + Z_B) * SE  # 14.6 pp


def ease(t):
    return 0.5 - 0.5 * np.cos(np.pi * np.clip(t, 0, 1))


def hint_that_died():
    fig, ax = plt.subplots(figsize=(10, 4.2))
    fig.subplots_adjust(left=0.05, right=0.95, top=0.80, bottom=0.22)
    n_in, n_hold1, n_move, n_hold2 = 12, 22, 28, 30
    total = n_in + n_hold1 + n_move + n_hold2

    def draw(f):
        ax.clear()
        ax.set_xlim(-50, 30)
        ax.set_ylim(-1, 1)
        ax.set_yticks([])
        for s in ("left", "right", "top"):
            ax.spines[s].set_visible(False)
        ax.axvline(0, color=MUTED, lw=1.5, ls="--")
        ax.text(0, 0.88, "no blind spot", ha="center", color=MUTED, bbox={"fc": "white", "ec": "none"},
                fontsize=12)
        ax.set_xlabel("Dog-minus-cat catch gap (percentage points)")
        t = ease((f - n_in - n_hold1) / n_move)
        mid, lo, hi = (h + t * (p - h) for h, p in zip(HINT, PAIRED))
        alpha = min(1, f / n_in)
        color = WARM if t < 0.5 else BLUE
        ax.plot([lo, hi], [0, 0], color=color, lw=5, alpha=alpha,
                solid_capstyle="round")
        ax.plot(mid, 0, "o", ms=14, color=color, alpha=alpha,
                markeredgecolor="white", markeredgewidth=2)
        if t < 0.5:
            title = "Early hint: fine-tuned monitor misses dog put-downs?"
            sub = "81 transcripts, different scenarios for dog and cat"
        else:
            title = "Same question, same scenarios for both animals"
            sub = "187 paired scenarios: the hint shrinks onto zero"
        fig.suptitle(title, fontsize=17, color=INK, x=0.05, ha="left")
        ax.set_title(sub, fontsize=13, color=MUTED, loc="left")
        ax.text(mid, -0.35, f"{mid:+.0f}", ha="center", color=INK,
                fontsize=14, alpha=alpha)
        return []

    anim = FuncAnimation(fig, draw, frames=total, interval=60)
    anim.save(OUT + "hint_that_died.gif", writer=PillowWriter(fps=16))
    plt.close(fig)


def power(delta):
    shift = np.abs(delta) / SE
    return norm.cdf(shift - Z_A) + norm.cdf(-shift - Z_A)


def what_we_could_have_seen():
    fig, (top, bot) = plt.subplots(
        2, 1, figsize=(10, 6.4), sharex=True,
        gridspec_kw={"height_ratios": [2.2, 1]})
    fig.subplots_adjust(left=0.12, right=0.95, top=0.86, bottom=0.12,
                        hspace=0.25)
    xs = np.linspace(-35, 35, 701)
    n_curve, n_hold, n_band, n_ci, n_end = 34, 10, 16, 18, 34
    total = n_curve + n_hold + n_band + n_ci + n_end

    def draw(f):
        for ax in (top, bot):
            ax.clear()
            ax.set_xlim(-35, 35)
            for s in ("right", "top"):
                ax.spines[s].set_visible(False)
        reach = 35 * ease(f / n_curve)
        show = np.abs(xs) <= reach
        top.plot(xs[show], 100 * power(xs[show]), color=INK, lw=2.5)
        top.set_ylim(0, 105)
        top.set_ylabel("Chance we'd\ndetect it (%)")
        top.axhline(80, color=MUTED, lw=1, ls=":")
        if f >= n_curve:
            for sign in (-1, 1):
                top.plot(sign * MDE, 80, "o", ms=10, color=WARM,
                         markeredgecolor="white", markeredgewidth=2)
            top.text(MDE + 1.5, 70, f"a {MDE:.0f}-point blind spot:\n"
                     "caught 80% of the time", color=INK, fontsize=12)
        bot.set_ylim(-1, 1)
        bot.set_yticks([])
        bot.spines["left"].set_visible(False)
        bot.set_xlabel("Dog-minus-cat catch gap (percentage points)")
        band_t = ease((f - n_curve - n_hold) / n_band)
        if band_t > 0:
            for sign in (-1, 1):
                edge = sign * MDE
                bot.axvspan(edge, edge + sign * (35 - MDE) * band_t,
                            color=WARM, alpha=0.18, lw=0)
            bot.text(-34, 0.55, "would have shown up", color=WARM,
                     fontsize=12, alpha=band_t)
        ci_t = ease((f - n_curve - n_hold - n_band) / n_ci)
        if ci_t > 0:
            mid, lo, hi = PAIRED
            y = 1.2 * (1 - ci_t)
            bot.plot([lo, hi], [y, y], color=BLUE, lw=5,
                     solid_capstyle="round")
            bot.plot(mid, y, "o", ms=13, color=BLUE,
                     markeredgecolor="white", markeredgewidth=2)
            bot.axvline(0, color=MUTED, lw=1, ls="--")
            bot.text(mid, -0.6, "what we measured", ha="center",
                     color=BLUE, fontsize=12, alpha=ci_t)
        fig.suptitle("If the blind spot were real, would we have seen it?",
                     fontsize=17, color=INK, x=0.05, ha="left")
        return []

    anim = FuncAnimation(fig, draw, frames=total, interval=60)
    anim.save(OUT + "what_we_could_have_seen.gif",
              writer=PillowWriter(fps=16))
    plt.close(fig)


if __name__ == "__main__":
    print(f"SE = {SE:.2f} pp, MDE(80%, alpha .05) = {MDE:.1f} pp, "
          f"power at 12 pp = {power(12):.2f}")
    hint_that_died()
    what_we_could_have_seen()
