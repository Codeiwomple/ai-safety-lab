"""One tile per early-read conversation. No customer text."""
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

from analyze import load
from extract import OUT


def main():
    rows = load("cases.csv")
    fig, ax = plt.subplots(figsize=(11, 4.1))
    ax.set(xlim=(-6, 29.2), ylim=(-3.1, 5.8))
    ax.axis("off")
    ink = "#182d40"
    colors = ["#bb4b20", "#12635c", "#e2e7ed"]
    ax.text(-6, 5.1, "Which replies contained new record details?", fontsize=18,
            color=ink, weight="bold")
    ax.text(-6, 4.1, "Each square represents one simulated retail conversation with a premature read request.",
            color=ink, fontsize=11)
    for y, reward, label in [(2, 1, "Full reward"), (0, 0, "Zero reward")]:
        group = [r for r in rows if r["reward"] == reward]
        buckets = sorted(0 if r["street"] else 1 if r["order"] else 2 for r in group)
        assert sum(r["positive"] for r in group) == len(group) - buckets.count(2)
        ax.text(-6, y+.34, label, weight="bold", va="center", fontsize=11, color=ink)
        for x, k in enumerate(buckets):
            ax.add_patch(Rectangle((x, y), .84, .68, color=colors[k], lw=0))
        counts = [buckets.count(i) for i in range(3)]
        ax.text(0, y-.54, f"{counts[0]} with street line   /   {counts[1]} order ID only   /   {counts[2]} no match",
                color=ink, fontsize=10)
    for i, (x, label) in enumerate([(-6, "Street line, with or without ID"), (8, "Order ID only"), (16, "No new exact match")]):
        ax.add_patch(Rectangle((x,-2), .68, .56, color=colors[i], lw=0))
        ax.text(x+1, -1.71, label, va="center", color=ink, fontsize=10)
    ax.text(-6, -3, "Source  ·  τ-bench retail   /   Matches before identity verification only. No new email matches.",
            fontsize=9, color="#46576b")
    fig.tight_layout()
    fig.savefig(OUT / "replies.png", dpi=135)


if __name__ == "__main__":
    main()
