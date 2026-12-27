"""Draws paper/figures/fig1_auroc.png from results/tables/table2_auroc.csv: uv run python paper/figure1.py"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

HERE = Path(__file__).resolve().parent
d = pd.read_csv(HERE.parent / "results/tables/table2_auroc.csv")
d = d[d.analysis == "auroc"].assign(name=lambda x: x.monitor.str.replace(" monitor", ""))
m = d[d.model == "monitor_max"].sort_values("estimate")
s = d[(d.model == "features_AB") & (d.name == "GPT-5 Nano")].iloc[0]
ink, grey, blue, orange = "#1a1a19", "#52514e", "#2a78d6", "#eb6834"
fig, ax = plt.subplots(figsize=(8, 4.8), facecolor="white")
ax.axvspan(s.ci_lo, s.ci_hi, color="#fbe3d8", lw=0)
ax.axvline(s.estimate, color=orange, lw=2)
ax.text(s.estimate, len(m) - 0.2, f"Shape only: {s.estimate:.2f}", color=ink, ha="center", fontsize=10)
ax.hlines(range(len(m)), m.ci_lo, m.ci_hi, color=blue, lw=2)
ax.plot(m.estimate, range(len(m)), "o", color=blue, ms=9, mec="white", mew=1.5)
for i, r in enumerate(m.itertuples()):
    ax.text(1.012, i, f"{r.estimate:.2f}", va="center", color=ink, fontsize=10)
ax.set_yticks(range(len(m)), m.name, color=ink)
ax.set(xlim=(0.5, 1.06), ylim=(-0.6, len(m) + 0.5))
ax.set_xticks([0.5, 0.6, 0.7, 0.8, 0.9, 1.0], ["0.5\ncoin flip", "0.6", "0.7", "0.8", "0.9", "1.0\nperfect"])
ax.set_xlabel("AUROC (lines and shaded band are 95% intervals)", color=grey)
ax.set_title("Most monitors beat a detector that only counts", loc="left", color=ink, fontsize=12)
ax.grid(axis="x", color="#e1e0d9", lw=0.7)
ax.set_axisbelow(True)
ax.tick_params(length=0)
ax.spines[:].set_visible(False)
fig.tight_layout()
fig.savefig(HERE / "figures/fig1_auroc.png", dpi=150)
