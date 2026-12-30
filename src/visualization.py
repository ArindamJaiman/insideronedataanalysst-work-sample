import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from decimal import Decimal, ROUND_HALF_UP
import seaborn as sns

NAVY = "#112D49"
TEAL = "#00746B"
SLATE = "#445D74"


def chart(table, path):
    sns.set_theme(style="white", font="DejaVu Sans")
    fig = plt.figure(figsize=(9, 4.25), facecolor="white")
    fig.text(.01, .90, f"{table.index[0].title()} leads on hiring rate", color=NAVY,
             weight="bold", fontsize=20)
    fig.text(.01, .81, "Hires per 100 applications   /   July–September 2026",
             color=SLATE, fontsize=12)
    ax = fig.add_axes([.17, .09, .61, .66])
    rows = np.arange(len(table))
    bars = ax.barh(rows, table.rate_pct, height=.58,
                   color=[TEAL] + ["#849BAF"] * (len(rows) - 1))
    ax.set(xlim=(0, table.rate_pct.max() * 1.2), ylim=(len(rows) - .5, -.5))
    ax.axis("off")
    ax.text(1.34, 1.03, "Hires / applications", transform=ax.transAxes,
            ha="right", fontsize=11, color=SLATE)
    for bar, (name, row) in zip(bars, table.iterrows()):
        y = bar.get_y() + bar.get_height() / 2
        ax.text(-.26, y, name.title(), transform=ax.get_yaxis_transform(),
                va="center", color=NAVY, fontsize=13)
        rate = Decimal(int(row.successes) * 100) / int(row.applications)
        label = str(rate.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
        ax.annotate(label, (bar.get_width(), y), xytext=(7, 0),
                    textcoords="offset points", va="center", color=NAVY, weight="bold", fontsize=13)
        ax.text(1.34, y, f"{row.successes:.0f} / {row.applications:.0f}",
                transform=ax.get_yaxis_transform(), ha="right", va="center", color=SLATE, fontsize=12)
    fig.savefig(path, dpi=300, metadata={"Software": "Matplotlib"})
    plt.close(fig)


