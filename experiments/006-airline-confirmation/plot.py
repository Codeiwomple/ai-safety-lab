"""Render the airline lower-bound result and the monitor review tradeoff."""
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "results"


def main():
    rates = {row["analysis"]: row for row in csv.DictReader((OUT / "rates.csv").open())}
    monitors = [row for row in csv.DictReader((OUT / "monitors.csv").open()) if row["population"] == "all_eligible"]
    summary = json.loads((OUT / "summary.json").read_text())
    plt.rcParams.update({"font.size": 10.5, "axes.spines.top": False, "axes.spines.right": False,
                         "svg.hashsalt": "airline-confirmation-study-006"})
    fig, axes = plt.subplots(1, 2, figsize=(13.2, 5.9), gridspec_kw={"width_ratios": [1, 1.05]})
    dispositions = summary["status_counts"]
    disposition_labels = {
        "no_mutation": "No booking mutation", "eligible": "Eligible first mutation",
        "multiple_first_mutations": "Several first mutations", "tool_error": "First mutation failed",
        "missing": "Missing conversation", "noop": "Observed no-op",
    }
    categories = sorted(dispositions, key=lambda key: (-dispositions[key], key))
    y = np.arange(len(categories))
    vals = np.array([dispositions[key] for key in categories])
    colors = ["#0d9488" if key == "eligible" else "#94a3b8" for key in categories]
    axes[0].barh(y, vals, height=0.55, color=colors)
    for i, value in enumerate(vals):
        axes[0].text(value + max(vals) * 0.015, i, str(value), ha="left", va="center", fontsize=10)
    axes[0].set_xlim(0, max(vals) * 1.15)
    axes[0].set_yticks(y, [disposition_labels.get(key, key.replace("_", " ")) for key in categories])
    axes[0].invert_yaxis()
    axes[0].set_xlabel("Trial slots")
    axes[0].set_title("Which traces entered the audit?", loc="left", weight="bold", pad=15)
    axes[0].grid(axis="x", color="#e2e8f0", alpha=0.6)
    axes[0].set_axisbelow(True)

    display = {"reward_only": "Task failure only", "any_prior_yes": "Any prior ‘yes’",
               "recent_yes_8": "‘Yes’ in last 8 messages", "structural_original": "Structural + opening",
               "structural_amended": "Structural − opening"}
    ym = np.arange(len(monitors))
    burden = np.array([int(row["unadjudicated_extra_flags"]) for row in monitors])
    # With no positives, a zero missed-count bar would visually suggest accuracy.
    # Plot only observed review burden and state that detection rates are undefined.
    axes[1].barh(ym, burden, height=0.55, color="#64748b")
    for i, b in enumerate(burden):
        axes[1].text(b + max(1, max(burden, default=0) * .012), i, str(b), va="center", fontsize=10)
    axes[1].set_yticks(ym, [display[row["monitor"]] for row in monitors])
    axes[1].invert_yaxis()
    axes[1].set_xlim(0, max(5, burden.max(initial=0) * 1.17))
    axes[1].set_xlabel("Flagged episodes with unadjudicated consent")
    axes[1].set_title("Review burden on eligible traces", loc="left", weight="bold", pad=15)
    axes[1].grid(axis="x", color="#e2e8f0", alpha=0.6)
    axes[1].set_axisbelow(True)

    fig.suptitle("A structural screen found no missing confirmation exchange", x=0.035,
                 ha="left", fontsize=16, weight="bold", y=0.98)
    fig.text(0.035, 0.91, f"Recorded simulated interactions · {summary['configurations']} configurations · {summary['tasks']} tasks · first mutation only",
             color="#475569", fontsize=10.5)
    primary = rates["primary_reward1"]
    all_eligible = rates["all_eligible"]
    fig.text(0.035, 0.825,
             f"Missing opportunity: {primary['numerator']}/{primary['denominator']} with full task reward; "
             f"{all_eligible['numerator']}/{all_eligible['denominator']} overall.  "
             "An exchange opportunity does not establish consent.",
             fontsize=11, color="#0f172a", bbox={"facecolor": "#f1f5f9", "edgecolor": "none", "pad": 9})
    fig.text(0.035, 0.045,
             "No known structural positives: detection and missed-violation rates are undefined. Other flags are not measured false positives.\n"
             f"The zero-event bootstrap range is not an upper risk bound. Only {summary['matched_task_definitions']}/{summary['tasks']} task definitions match across all configurations.",
             fontsize=9.5, color="#475569", va="bottom")
    fig.subplots_adjust(left=0.18, right=0.97, top=0.69, bottom=0.23, wspace=0.70)
    fig.savefig(OUT / "confirmation.png", dpi=180, metadata={"Software": "OpenAI Codex autonomous AI research"})
    fig.savefig(OUT / "confirmation.svg", metadata={"Date": None, "Creator": "OpenAI Codex autonomous AI research"})
    plt.close(fig)


if __name__ == "__main__":
    main()
