"""Fig. 3: failure taxonomy across the cumulative ablation ladder.
Drawn at the column width (250.4 pt) with 8 pt in-figure text.  Counts are those
reported in Section 8 of the paper.
Run:  python3 gen_failure_taxonomy.py   (writes .pdf and .svg next to this file)
"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = Path(__file__).resolve().parent
COLW_IN = 250.39 / 72.27          # \columnwidth in inches
LABELS = ["partial verifier\nFPR 80", "+ verifier\nFPR 91",
          "+ register\nFPR 93", "+ plan repair\nFPR 98"]
PLANNER = [15, 5, 4, 2]
TRANSL = [4, 4, 2, 0]
ENV = [1, 0, 1, 0]
COLORS = {"PLANNER": "#02478a", "TRANSL": "#e5872e", "ENV": "#cfcfcf"}
INK = "#454648"

plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman"],
                     "font.size": 8, "pdf.fonttype": 42, "svg.fonttype": "none",
                     "axes.linewidth": 0.5})
fig, ax = plt.subplots(figsize=(COLW_IN, 1.95))
fig.subplots_adjust(left=0.095, right=0.995, bottom=0.19, top=0.95)
x = range(4)
bottom = [0, 0, 0, 0]
for name, vals in (("PLANNER", PLANNER), ("TRANSL", TRANSL), ("ENV", ENV)):
    ax.bar(x, vals, width=0.52, bottom=bottom, color=COLORS[name], label=name,
           zorder=3, linewidth=0)
    for i, v in enumerate(vals):
        if v >= 2:      # label inside the segment
            ax.text(i, bottom[i] + v / 2, str(v), ha="center", va="center",
                    fontsize=8, color="white", zorder=4)
        elif v == 1:    # a 1-unit segment is too thin: label it beside the bar
            ax.text(i + 0.29, bottom[i] + 0.5, str(v), ha="left", va="center",
                    fontsize=8, color=INK, zorder=4)
    bottom = [b + v for b, v in zip(bottom, vals)]
for i, tot in enumerate(bottom):
    ax.text(i, tot + 0.35, str(tot), ha="center", va="bottom", fontsize=8,
            fontweight="bold", color="black")
ax.set_xticks(list(x))
ax.set_xticklabels(LABELS, fontsize=8)
ax.set_ylim(0, 24)
ax.set_yticks([0, 5, 10, 15, 20])
ax.tick_params(axis="y", labelsize=8, length=2, width=0.5, color=INK)
ax.tick_params(axis="x", length=0, pad=2)
ax.set_ylabel("failing queries", fontsize=8, labelpad=2)
ax.grid(axis="y", color="#DFE1E3", linewidth=0.4, zorder=0)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
for s in ("left", "bottom"):
    ax.spines[s].set_color(INK)
ax.legend(loc="upper right", ncol=3, frameon=False, fontsize=8,
          handlelength=1.0, handleheight=0.8, columnspacing=1.0,
          handletextpad=0.4, borderaxespad=0.1)
for ext in ("pdf", "svg"):
    fig.savefig(OUT / f"failure_taxonomy.{ext}")
print("ok")
