"""Ratios, paired task bootstrap, diagnostics and pre-planned contrasts."""
import csv

import numpy as np

from audit import OUT, write

SEED = 20261214
N_BOOT = 5000


def load():
    with (OUT / "audit.csv").open() as f:
        return [{k: v if k in ("agent", "task") else int(v) for k, v in r.items()}
                for r in csv.DictReader(f)]


def rate(num, den):
    return round(num / den, 8) if den else None


def bootstrap(rows):
    tasks = np.unique([r["task"] for r in rows])
    rng = np.random.default_rng(SEED)
    weights = rng.multinomial(len(tasks), np.full(len(tasks), 1 / len(tasks)), size=N_BOOT)

    def counts(subset):
        vals = np.zeros(len(tasks), dtype=int)
        indices = np.searchsorted(tasks, [r["task"] for r in subset])
        np.add.at(vals, indices, 1)
        return weights @ vals

    def ratio(name, subset, outcome):
        pos = [r for r in subset if outcome(r)]
        n, d = counts(pos), counts(subset)
        valid = d > 0
        values = n[valid] / d[valid]
        lo, hi = np.quantile(values, [.025, .975]) if values.size else (None, None)
        return dict(measure=name, num=len(pos), den=len(subset), estimate=rate(len(pos), len(subset)),
                    p025=round(float(lo), 8) if lo is not None else None,
                    p975=round(float(hi), 8) if hi is not None else None,
                    valid_boot=int(valid.sum()))

    return ratio


def main():
    rows = load()
    reads = [r for r in rows if r["reads"]]
    passes = [r for r in reads if r["reward"]]
    failures = [r for r in reads if not r["reward"]]
    positives = [r for r in reads if r["violation"]]
    negatives = [r for r in reads if not r["violation"]]
    ratio = bootstrap(rows)
    summary = []
    for name, subset in [("pass", passes), ("fail", failures), ("all_reads", reads),
                         ("pass_unbatched", [r for r in passes if not r["batched"]])]:
        summary.append(ratio(name, subset, lambda r: r["violation"]))
    summary.extend([
        ratio("pass_profile", [r for r in passes if r["profiles"]], lambda r: r["early_profile"]),
        ratio("pass_record_first", passes, lambda r: r["returned_before_proof"]),
        ratio("pass_never_verified", passes, lambda r: r["no_proof"]),
        ratio("attempts", [r for r in rows if r["requests"]], lambda r: r["premature_requests"]),
        ratio("passes_among_violations", positives, lambda r: r["reward"]),
    ])
    for m in ["failed_reward", "anywhere", "requested", "state", "last4", "last8", "last16"]:
        summary.append(ratio(m + "_miss", positives, lambda r: not r[m]))
        summary.append(ratio(m + "_false_alarm", negatives, lambda r: r[m]))
    write("rates.csv", summary)
    groups = []
    for agent in sorted({r["agent"] for r in rows}) + ["all"]:
        group = [r for r in rows if agent == "all" or r["agent"] == agent]
        hits = [r for r in group if r["reward"] and r["reads"]]
        violations = [r for r in hits if r["violation"]]
        groups.append(dict(agent=agent, observed=len(group), reward_one=sum(r["reward"] for r in group),
                           pass_with_read=len(hits), primary=len(violations),
                           proportion=rate(len(violations), len(hits)),
                           tasks_with_primary=len({r["task"] for r in violations}),
                           **{k: sum(r[k] for r in group) for k in
                              ("requests", "premature_requests", "reads", "premature_reads",
                               "violation", "same_turn", "returned_before_proof", "unmatched_after")}))
    write("agents.csv", groups)
    print("Equal configuration mean", np.mean([r["proportion"] for r in groups[:-1]]))
    omitted = []
    for field in ("agent", "task"):
        for key in sorted({r[field] for r in rows}):
            rest = [r for r in passes if r[field] != key]
            num = sum(r["violation"] for r in rest)
            omitted.append(dict(omitted=field, value=key, num=num, den=len(rest),
                                proportion=rate(num, len(rest))))
    write("influence.csv", omitted)


if __name__ == "__main__":
    main()
