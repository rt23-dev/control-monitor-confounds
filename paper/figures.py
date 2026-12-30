"""Draws the paper's figures as PDFs from results/ and paper/session_effects.json: uv run python paper/figures.py"""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from confounds.calibration import flag_levels, linuxarena  # noqa: E402

HERE = Path(__file__).resolve().parent
TABLES, OUT = HERE.parent / "results/tables", HERE / "figures"
BLUE, ORANGE, GREY, LIGHT = "#2a78d6", "#eb6834", "#777777", "#a9c9ef"
plt.rcParams.update(
    {
        "font.family": "serif",
        "font.serif": ["STIXGeneral"],
        "mathtext.fontset": "stix",
        "font.size": 9,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.linewidth": 0.6,
        "xtick.major.width": 0.6,
        "ytick.major.width": 0.6,
        "pdf.fonttype": 42,
    }
)


def save(fig, name):
    fig.tight_layout()
    fig.savefig(OUT / f"{name}.pdf", metadata={"CreationDate": None})
    plt.close(fig)


def log_ticks(axis, ticks):
    axis.set_ticks(ticks, [str(t) for t in ticks])
    axis.set_minor_locator(matplotlib.ticker.NullLocator())


def clustering():
    data = linuxarena()
    fig, axes = plt.subplots(1, 2, figsize=(5.8, 2.2), sharey=True)
    for ax, monitor in zip(axes, ("GPT-5.4", "Gemini Pro"), strict=True):
        H = data[monitor][0]
        flags = np.sort(H @ flag_levels(H.sum(0), 0.01)[0])[::-1]
        heavy = int((np.cumsum(flags) < 0.8 * flags.sum()).sum() + 1)
        print(f"{monitor}: {flags.sum():.1f} flags, 80% in {heavy} trajectories, largest {flags[0]:.1f}")
        ax.bar(range(1, 61), flags[:60], width=0.8, color=[BLUE] * heavy + [LIGHT] * (60 - heavy))
        ax.set_title(f"{monitor}: 80% in {heavy} trajectories", fontsize=9)
        ax.set_xlabel("Honest trajectories, sorted")
        ax.set_xlim(0, 61)
    axes[0].set_ylabel("False alarms")
    save(fig, "clustering")


def tasks_needed():
    d = pd.read_csv(TABLES / "table6_tasks_needed.csv").iloc[::-1]
    y = range(len(d))
    fig, ax = plt.subplots(figsize=(5.2, 2.9))
    ax.hlines(y, d.needed_low, d.needed_high, color=BLUE, lw=1.3)
    ax.plot(d.tasks_needed, y, "o", color=BLUE, ms=4.5)
    ax.axvline(20, color=GREY, lw=0.7, ls=":")
    ax.set(xscale="log", xlim=(10, 260), xlabel="Honest tasks needed (log scale)")
    ax.set_yticks(y, d.monitor)
    log_ticks(ax.xaxis, [10, 20, 50, 100, 200])
    save(fig, "tasks_needed")


def formula():
    a = pd.read_csv(TABLES / "table6b_rule_linuxarena.csv")
    b = pd.read_csv(TABLES / "table7_rule_second_dataset.csv")
    fig, ax = plt.subplots(figsize=(3.6, 3.2))
    line = [4, 400]
    ax.fill_between(line, [2, 200], [8, 800], color="#eeeeee", lw=0)
    ax.plot(line, line, color=GREY, lw=0.7)
    ax.plot(a.theory, a.tasks_needed, "o", color=BLUE, ms=3.5, label="LinuxArena")
    ax.plot(b.theory, b.tasks_needed, "D", color=ORANGE, ms=4, label="Session experiment")
    ax.set(xscale="log", yscale="log", xlim=line, ylim=line)
    ax.set(xlabel="Tasks predicted by Eq. (2)", ylabel="Tasks required in simulation")
    log_ticks(ax.xaxis, [5, 10, 20, 50, 100, 200])
    log_ticks(ax.yaxis, [5, 10, 20, 50, 100, 200])
    ax.legend(loc="lower right", frameon=False)
    save(fig, "formula")


GROUPS = {
    "No earlier truncation": "No task cut short yet",
    "After a truncation": "After a task was cut short",
    "After a truncation, excluding\nsessions that returned": "Same, without sessions\nthat went back",
}


def session_effects():
    rows = json.loads((HERE / "session_effects.json").read_text(encoding="utf-8"))["rows"][::-1]
    fig, axes = plt.subplots(1, 2, figsize=(5.8, 1.9), sharey=True)
    names = (("log_odds", 1, "Mean suspicion (log-odds)"), ("flag_rate", 100, "Flag rate (percentage points)"))
    for ax, (key, k, label) in zip(axes, names, strict=True):
        ax.axvline(0, color=GREY, lw=0.7, ls=":")
        for y, r in enumerate(rows):
            e = r[key]
            ax.hlines(y, e["low"] * k, e["high"] * k, color=BLUE, lw=1.3)
            ax.plot(e["estimate"] * k, y, "o", color=BLUE, ms=4.5)
        ax.set_xlabel(label)
        ax.set_yticks(range(len(rows)), [GROUPS.get(r["group"], r["group"]) for r in rows])
        ax.set_ylim(-0.5, len(rows) - 0.5)
    save(fig, "session_effects")


def auroc():
    d = pd.read_csv(TABLES / "table2_auroc.csv")
    d = d[d.analysis == "auroc"].assign(name=lambda x: x.monitor.str.replace(" monitor", ""))
    m = d[d.model == "monitor_max"].sort_values("estimate")
    s = d[(d.model == "features_AB") & (d.name == "GPT-5 Nano")].iloc[0]
    fig, ax = plt.subplots(figsize=(5.2, 2.9))
    ax.axvspan(s.ci_lo, s.ci_hi, color="#fbe3d8", lw=0)
    ax.axvline(s.estimate, color=ORANGE, lw=1)
    ax.hlines(range(len(m)), m.ci_lo, m.ci_hi, color=BLUE, lw=1.3)
    ax.plot(m.estimate, range(len(m)), "o", color=BLUE, ms=4.5)
    ax.set_yticks(range(len(m)), m.name)
    ax.set(xlim=(0.5, 1.005), xlabel="AUROC")
    save(fig, "auroc")


if __name__ == "__main__":
    clustering()
    tasks_needed()
    formula()
    session_effects()
    auroc()
