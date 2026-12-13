"""Show agent-level changes and compute leave-one-agent-out estimates."""
import csv

import matplotlib.pyplot as plt
import numpy as np

from run import OUT, write

LABELS = {
    "claude-opus-4-7": "Claude Opus 4.7", "claude-opus-4-8": "Claude Opus 4.8",
    "claude-opus-5": "Claude Opus 5", "glm-5-2": "GLM 5.2",
    "grok-4-5": "Grok 4.5", "inkling": "Inkling", "kimi-k3": "Kimi K3",
    "qwen3-8-max": "Qwen 3.8 Max", "mean": "Eight-agent mean",
}


def contrast(path, left, right, metric):
    with (OUT / path).open() as f:
        rows = {(r["agent"], r["policy"]): float(r[metric])
                for r in csv.DictReader(f) if r.get("budget", "time10") == "time10"}
    return np.array([rows[a, left] - rows[a, right] for a in LABELS])


def main():
    planned = contrast("means.csv", "rate", "history", "hits")
    all_hits = contrast("exploration.csv", "short_screen", "lottery", "hits")
    subset = contrast("exploration.csv", "short_screen", "lottery", "zero_hits")
    write("influence.csv", ("omitted", "rate_minus_history", "short_minus_lottery",
                            "short_minus_lottery_zero"),
          ((a, *(np.delete(x[:-1], i).mean() for x in (planned, all_hits, subset)))
           for i, a in enumerate(list(LABELS)[:-1])))
    fig, axes = plt.subplots(1, 2, figsize=(10.8, 5.8))
    fig.subplots_adjust(left=.202, right=.963, top=.735, bottom=.19, wspace=.25)
    ink, muted = "#182d40", "#43566a"
    fig.text(.035, .912, "How much did the retry rule change discoveries?", fontsize=18,
             weight="bold", color=ink)
    fig.text(.035, .85, "Additional successes per agent under a ten-median-duration deadline",
             fontsize=12, color=muted)
    titles = ["All tasks  ·  planned comparison", "No prior successes  ·  exploratory"]
    subtitles = ["Time-adjusted history minus history", "Shortest two misses minus random two*"]
    for ax, values, title, subtitle in zip(axes, (planned, subset), titles, subtitles, strict=True):
        ax.set_title(title, color=ink, loc="left", fontsize=12, weight="bold", pad=25)
        ax.text(0, 1.03, subtitle, transform=ax.transAxes, fontsize=10, color=muted)
        ax.axhspan(7.53, 8.5, color="#e9eef4")
        ax.axvline(0, lw=1.2, color="#647889")
        for y, value in enumerate(values):
            color = "#ab4518" if value < 0 else "#00685f"
            ax.plot([0, value], [y, y], color=color, lw=2)
            ax.scatter(value, y, s=38, color=color)
            side = 1 if value >= 0 else -1
            ax.text(value + .045*side, y, f"{value:+.2f}", va="center",
                    ha="left" if side > 0 else "right", color=color, fontsize=10)
        ax.set(yticks=np.arange(9), yticklabels=list(LABELS.values()) if ax is axes[0]
               else [""]*9, xlim=(-.71, 1.13), xticks=[-.5, 0, .5, 1], ylim=(8.5, -.5))
        ax.grid(axis="x", lw=.6, color="#dce2e7")
        ax.set_axisbelow(True)
        ax.tick_params(length=0, pad=6, labelsize=10, colors=ink)
        ax.spines[:].set_visible(False)
    fig.text(.035, .08, "* Both rules reserve two retries for tasks with no prior success, then rank remaining misses by history.",
             fontsize=10, color=muted)
    fig.text(.035, .033, "Source  ·  τ-bench banking knowledge, 86 unchanged tasks, four trials per task and agent. Simulated order.",
             fontsize=9, color=muted)
    fig.savefig(OUT / "effects.png", dpi=145)


if __name__ == "__main__":
    main()
