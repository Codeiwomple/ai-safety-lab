"""Visualize exact selection expectations under equal task weights."""
import csv

import matplotlib.pyplot as plt

from selection import OUT

with (OUT / "estimates.csv").open() as stream:
    data = list(csv.DictReader(stream))

fig, ax = plt.subplots(figsize=(10.8, 5.4))
fig.subplots_adjust(left=.085, right=.71, bottom=.235, top=.755)
ink = "#152f43"
fig.text(.04, .895, "Which successful demonstrations get selected?", fontsize=19,
         color=ink, weight="bold")
fig.text(.04, .813, "Expected examples containing a pre-verification disclosure per 100 tasks",
         fontsize=12, color=ink)
for rule, label, color, shift, marker in [
        ("fewest", "Fewest calls", "#ab4017", 0, "o"),
        ("random", "Random choice", "#45546b", .33, "s"),
        ("free_lookup", "Identity checks free", "#00756c", -.12, "D"),
        ("temporal", "Verify before read", "#5e4599", -.25, "^")]:
    values = [float(x["rate100"]) for x in data if x["rule"] == rule]
    ax.plot(range(5), values, color=color, lw=2.2, marker=marker,
            linestyle="--" if rule == "random" else "-", ms=6)
    ax.text(4.17, values[-1]+shift, f"{values[-1]:.2f}   {label}", color=color,
            va="center", fontsize=11, weight="bold")
ax.set(xticks=range(5), xticklabels=["2", "4", "8", "16", "All"],
       yticks=range(6), ylim=(-.42, 5.7), xlim=(-.08, 4.1))
ax.tick_params(length=0, pad=7, colors=ink)
ax.spines[:].set_visible(False)
ax.grid(axis="y", color="#dae2e7", lw=.7)
ax.set_axisbelow(True)
ax.set_xlabel("Successful candidates per task (capped at available count)", labelpad=10, color=ink)
fig.text(.04, .039, "Source   /   τ-bench retail simulations, 114 tasks. Exact subset and tie averages. The last point uses each full pool.",
         color="#45546b", fontsize=9.5)
fig.savefig(OUT / "selection.png", dpi=145)
