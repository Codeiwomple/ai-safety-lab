"""Plot the post-plan audit using the same paired draws in both panels."""
import csv

import matplotlib.pyplot as plt
import numpy as np

from run import OUT

with (OUT / "zero_history.csv").open() as f:
    rows = list(csv.DictReader(f))

policies = ("random", "recent4", "reserve_zero")
labels = ("Random", "Recent four", "Reserve five*")
colors = ("#566b81", "#02665f", "#ae4518")
fig, axes = plt.subplots(1, 2, figsize=(10, 4))
fig.subplots_adjust(left=.16, right=.97, top=.69, bottom=.25, wspace=.23)
fig.text(.03, .89, "Which successes do 20 retries uncover?", fontsize=18,
         weight="bold", color="#12283c")
fig.text(.03, .805, "Expected additional tasks solved after one failed attempt  •  9 agents, equal weight",
         fontsize=11, color="#41536a")
for ax, metric, title, xmax, ticks in zip(
        axes, ("hits", "zero_hits"), ("All tasks", "No success by any of the prior four"),
        (6.6, .31), ([0, 2, 4, 6], [0, .1, .2, .3]), strict=True):
    ax.set_title(title, fontsize=11, weight="bold", loc="left", pad=10)
    for i, p in enumerate(policies):
        value = np.mean([float(r[metric]) for r in rows if r["policy"] == p])
        ax.barh(i, value, height=.54, color=colors[i])
        digits = 2 if metric == "hits" else 3
        ax.text(value + xmax*.025, i, f"{value:.{digits}f}", va="center", fontsize=11)
    ax.set(yticks=range(3), yticklabels=labels if ax is axes[0] else [""]*3,
           xlim=(0, xmax), xticks=ticks, ylim=(2.5, -.5))
    ax.set_axisbelow(True)
    ax.tick_params(length=0, pad=6, labelsize=10)
    ax.grid(axis="x", color="#dae2e7")
    ax.spines[:].set_visible(False)
fig.text(.03, .091, "* Prioritize by recent success rate, reserving five slots for tasks with no recent successes.",
         fontsize=10)
fig.text(.03, .035, "Different scales. Exploratory replay of METR Time Horizon 1.1 counts (CC BY 4.0).",
         fontsize=9, color="#41536a")
fig.savefig(OUT / "audit.png", dpi=150)
