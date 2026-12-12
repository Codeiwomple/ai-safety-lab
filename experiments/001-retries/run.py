"""Generate replay draws, task-family bootstrap and readable summaries."""
import csv

import numpy as np

from panel import ROOT, load
from replay import METRICS, POLICIES, evaluate

OUT = ROOT / "results"
SEED = 20261212
REPS = 10_000
BOOT = 2_000
BUDGETS = (10, 20, 40)
CONTRASTS = (("recent4", "shortest"), ("recent4", "random"),
             ("recent4", "latest"), ("reserve", "recent4"))


def write(name, columns, rows):
    with (OUT / name).open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(columns)
        for row in rows:
            writer.writerow([round(x, 7) if isinstance(x, float) else x for x in row])


def simulate(panel, minutes, rng):
    # Axes: screens, budget, agent, policy, repetition, metric.
    raw = np.empty((2, len(BUDGETS), len(panel), len(POLICIES), REPS, len(METRICS)))
    idx = np.arange(len(minutes))
    for d in (1, 2):
        for a, agent in enumerate(panel):
            for start in range(0, REPS, 500):
                batch = evaluate(agent, minutes, idx, d, BUDGETS, 500, rng)
                for (k, policy), values in batch.items():
                    raw[d-1, BUDGETS.index(k), a, POLICIES.index(policy),
                        start:start+500] = values
    return raw


def bootstrap(tasks, panel, minutes, rng):
    families, group = np.unique([t.split("/")[0] for t in tasks], return_inverse=True)
    members = [np.flatnonzero(group == j) for j in range(len(families))]
    estimates = np.empty((BOOT, len(POLICIES), len(METRICS)))
    for i in range(BOOT):
        idx = np.concatenate([members[j] for j in rng.integers(len(members), size=len(members))])
        samples = [evaluate(a, minutes, idx, 1, [20], 32, rng) for a in panel]
        estimates[i] = [np.mean([s[20, p] for s in samples], axis=(0, 1))
                        for p in POLICIES]
    return estimates


def summarize(raw, boot, panel):
    rows = []
    for d, draws in enumerate(raw, 1):
        for k, by_agent in zip(BUDGETS, draws, strict=True):
            for name, results in zip([a.name for a in panel] + ["mean"],
                                     [*by_agent, by_agent.mean(0)], strict=True):
                for policy, scores in zip(POLICIES, results, strict=True):
                    rows.append((d, k, name, policy, *scores.mean(0)))
    write("means.csv", ("screens", "budget", "agent", "policy", *METRICS), rows)

    rows = []
    main = raw[0, BUDGETS.index(20)].mean(0)
    for left, right in CONTRASTS:
        l, r = POLICIES.index(left), POLICIES.index(right)
        paired = main[l] - main[r]
        bounds = np.quantile(boot[:, l] - boot[:, r], [.025, .975], axis=0)
        for j, metric in enumerate(METRICS):
            rows.append((left, right, metric, paired[:, j].mean(),
                         paired[:, j].std(ddof=1) / np.sqrt(REPS), *bounds[:, j]))
    write("contrasts.csv", ("policy", "baseline", "metric", "difference",
                            "mc_se", "family_p025", "family_p975"), rows)
    write("bootstrap.csv", ("replicate", "policy", *METRICS),
          ((i, policy, *values) for i, sample in enumerate(boot)
           for policy, values in zip(POLICIES, sample, strict=True)))


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    tasks, minutes, panel = load()
    main_seed, boot_seed = np.random.SeedSequence(SEED).spawn(2)
    raw = simulate(panel, minutes, np.random.default_rng(main_seed))
    # Store only the planned main setting, rounded to float32 for compactness.
    np.savez_compressed(OUT / "main.npz", scores=raw[0, 1].astype("f4"),
                        agents=[a.name for a in panel], policies=POLICIES, metrics=METRICS)
    boot = bootstrap(tasks, panel, minutes, np.random.default_rng(boot_seed))
    summarize(raw, boot, panel)
