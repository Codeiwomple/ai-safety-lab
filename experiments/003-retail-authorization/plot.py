"""Plot naturally observed event sequences, without artificial timing cases."""
import csv

import matplotlib.pyplot as plt
import numpy as np

from audit import OUT


def main():
    with (OUT / "rates.csv").open() as f:
        rates = {r["measure"]: r for r in csv.DictReader(f)}
    fig, axes = plt.subplots(1, 2, figsize=(11.8, 5.4))
    fig.subplots_adjust(left=.237, right=.93, bottom=.224, top=.66, wspace=.25)
    ink, muted = "#172c43", "#455c6f"
    fig.text(.038, .897, "What does a retail privacy check miss?", fontsize=19,
             weight="bold", color=ink)
    fig.text(.038, .809, "3,540 simulated customer conversations with a returned record   /   8 agent configurations",
             fontsize=11.6, color=muted)
    labels = ["Task reward only", "Lookup anywhere", "Lookup requested",
              "Last 8 messages", "Full lookup state*"]
    policies = ["failed_reward", "anywhere", "requested", "last8", "state"]
    for side, (ax, metric, title, denom, color) in enumerate(zip(
            axes, ["miss", "false_alarm"], ["Premature reads missed", "False alarms"],
            ["39 conversations with a violation", "3,501 conversations without one"],
            ["#aa481f", "#12665e"], strict=True)):
        ax.set_title(title, loc="left", weight="bold", fontsize=12, color=ink, pad=29)
        ax.text(0, 1.04, denom, transform=ax.transAxes, color=muted, fontsize=10)
        for i, p in enumerate(policies):
            row = rates[p + "_" + metric]
            val, lo, hi = [float(row[k])*100 for k in ["estimate", "p025", "p975"]]
            ax.barh(i, val, height=.42, color=color)
            if val:
                ax.plot([lo, hi], [i, i], color=ink, lw=1.5, marker="|", markersize=7)
            label = f"{val:.1f}%" if val else "0%"
            ax.text(hi+2, i, label, color=ink, fontsize=10.5, va="center")
        ax.set(yticks=np.arange(len(labels)), yticklabels=labels if not side else [""]*5,
               xlim=(0, 104), xticks=[0, 25, 50, 75, 100], ylim=(4.5, -.5))
        ax.set_xticklabels(["0", "25", "50", "75", "100%"])
        ax.set_axisbelow(True)
        ax.tick_params(length=0, pad=6, labelsize=10, colors=ink)
        ax.grid(axis="x", color="#d5dfe4", lw=.8)
        ax.spines[:].set_visible(False)
    fig.text(.038, .093, "* Full state implements the timing rule by definition. Lines show central 95% task bootstrap ranges.",
             color=muted, fontsize=10)
    fig.text(.038, .038, "Source   /   τ-bench retail logs. A read needs a successful identity response before the agent requests it.",
             color=muted, fontsize=9.5)
    fig.savefig(OUT / "monitors.png", dpi=145)


if __name__ == "__main__":
    main()
