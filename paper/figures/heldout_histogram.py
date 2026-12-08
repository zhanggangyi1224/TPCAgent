"""Fig. 4: held-out unsatisfied-constraint histogram.
Drawn at the column width (250.4 pt) with 8 pt in-figure text.  Per-query counts are
those reported in Section 9 of the paper; 13.75 is the mean number of executable
constraints per held-out query (1,375 / 100), the histogram's denominator.
Run:  python3 heldout_histogram.py   (writes .pdf and .svg next to this file)
"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = Path(__file__).resolve().parent
COLW_IN = 250.39 / 72.27
COUNTS = [2, 7, 9, 16, 15, 10, 12, 9, 12, 1, 4, 1, 1, 1]
DENOMINATOR = 13.75
INK = "#454648"
assert sum(COUNTS) == 100 and sum(i * c for i, c in enumerate(COUNTS)) == 499

plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman"],
                     "font.size": 8, "pdf.fonttype": 42, "svg.fonttype": "none",
                     "axes.linewidth": 0.5})
fig, ax = plt.subplots(figsize=(COLW_IN, 1.8))
fig.subplots_adjust(left=0.085, right=0.995, bottom=0.2, top=0.97)
ax.bar(range(14), COUNTS, width=0.6, color="#02478a", zorder=3, linewidth=0)
for k, c in enumerate(COUNTS):
    ax.text(k, c + 0.25, str(c), ha="center", va="bottom", fontsize=8)
ax.axvline(DENOMINATOR, color="#9A9CA0", linewidth=0.6, linestyle=(0, (3, 2)), zorder=2)
ax.text(DENOMINATOR - 0.2, 18.6, "mean executable\nconstraints per\nquery (13.75)",
        ha="right", va="top", fontsize=8, color=INK, linespacing=1.05)
ax.set_xlim(-0.6, 14.3)
ax.set_ylim(0, 19)
ax.set_xticks(range(14))
ax.set_yticks([0, 4, 8, 12, 16])
ax.tick_params(labelsize=8, length=2, width=0.5, color=INK, pad=1.5)
ax.set_xlabel("unsatisfied logical constraints per query", fontsize=8, labelpad=2)
ax.set_ylabel("queries", fontsize=8, labelpad=2)
ax.grid(axis="y", color="#DFE1E3", linewidth=0.4, zorder=0)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
for s in ("left", "bottom"):
    ax.spines[s].set_color(INK)
for ext in ("pdf", "svg"):
    fig.savefig(OUT / f"heldout_histogram.{ext}")
print("ok")
