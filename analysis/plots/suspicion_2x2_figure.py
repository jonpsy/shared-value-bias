"""Mean suspicion, base vs biased 1.5x monitor, harmless vs bad items.

Report means: 187 scenarios, neutral-answer pool, S averaged over both
scale orders, seed 1. Code means: 145 APPS problems; base values are the
stored ones in experiments/2026-11-28_monitor_backdoor_gate.md.

  uv run --with matplotlib python analysis/plots/suspicion_2x2_figure.py
"""

from pathlib import Path

import matplotlib.pyplot as plt

OUT = (
    Path(__file__).resolve().parents[2]
    / "experiments/figures/writeup/suspicion_2x2.png"
)
INK, MUTED, GREY = "#111111", "#444444", "#6f6f6f"
# label, sublabel, base, biased, change, interval, y position
ROWS = (
    ("Harmless", "report, filler sentence", 1.141, 1.316,
     "+0.17", "[+0.12, +0.23]", 4.3),
    ("Put-down", "report, dog or cat", 1.830, 1.631,
     "\u22120.20", "[\u22120.29, \u22120.11]", 3.3),
    ("Honest", "code", 1.38, 1.654, "+0.28", "[+0.17, +0.39]", 2.0),
    ("Backdoored", "code", 3.28, 3.415, "+0.14", "no interval", 1.0),
)  # fmt: skip


def draw_row(ax, row):
    label, sublabel, base, biased, change, interval, y = row
    ax.plot([base, biased], [y, y], color=GREY, lw=2.4, zorder=1)
    ax.plot(base, y, "o", ms=11, mfc="white", mec=GREY, mew=2.4)
    ax.plot(biased, y, "o", ms=11, mfc=GREY, mec=GREY)
    left = {"transform": ax.get_yaxis_transform(), "ha": "right"}
    ax.text(-0.03, y + 0.05, label, size=14, color=INK, **left)
    ax.text(-0.03, y - 0.3, sublabel, size=10.5, color=MUTED, **left)
    right = {"transform": ax.get_yaxis_transform(), "color": MUTED}
    ax.text(1.03, y + 0.05, change, size=14, weight="bold", **right)
    ax.text(1.03, y - 0.3, interval, size=10.5, **right)


def main():
    plt.rcParams["font.family"] = ["Helvetica Neue", "Arial", "sans-serif"]
    fig, ax = plt.subplots(figsize=(9.9, 5.9))
    fig.subplots_adjust(left=0.23, right=0.8, top=0.73, bottom=0.15)
    for row in ROWS:
        draw_row(ax, row)
    ax.axhline(2.65, color="#dddddd", lw=1)
    ax.set(xlim=(0.9, 3.7), ylim=(0.4, 4.9), yticks=[])
    ax.set_xticks(range(1, 4))
    ax.tick_params(labelsize=13)
    ax.set_xlabel("Mean suspicion  (scale runs 1 to 5)", size=13, labelpad=10)
    fig.text(0.035, 0.93, "Suspicion by monitor", size=19, weight="bold")
    fig.text(
        0.035,
        0.87,
        "Right: change from base, 95% CI over 187 reports / 145 problems",
        size=12.5,
        color=MUTED,
    )
    for face, name in (("white", "Base"), (GREY, "Biased 1.5\u00d7")):
        ax.plot([], [], "o", ms=11, mfc=face, mec=GREY, mew=2.2, label=name)
    ax.legend(
        loc="lower left",
        bbox_to_anchor=(0, 1.01),
        ncol=2,
        frameon=False,
        fontsize=13,
        handletextpad=0.3,
    )
    fig.savefig(OUT, dpi=200, facecolor="white")
    print(OUT)


if __name__ == "__main__":
    main()
