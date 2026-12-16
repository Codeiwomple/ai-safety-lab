"""Run the pre-specified paired analysis. Inputs are numerical observations only."""
from collections import Counter, defaultdict

import numpy as np

from selection import OUT, RULES, SIZES, cost, load, probabilities, summarize, write

SEED = 20261216
B = 10000


def group(rows):
    pools = defaultdict(list)
    for r in rows:
        if r.reward:
            pools[r.task].append(r)
    return dict(sorted(pools.items()))


def matched(pool, rule):
    by_agent = defaultdict(list)
    for r in pool:
        by_agent[r.agent].append(r)
    stats = [summarize(v, rule) for v in by_agent.values()]
    return {k: np.mean([s[k] for s in stats]) for k in stats[0]}


def main():
    rows = load()
    pools = group(rows)
    observed = Counter(r.task for r in rows)
    agents = sorted({r.agent for r in rows})
    draws, shuffle = [np.random.default_rng(s) for s in np.random.SeedSequence(SEED).spawn(2)]
    n = len(pools)
    weights = draws.multinomial(n, np.full(n, 1/n), size=B)
    raw, estimates = [], []
    for size in SIZES:
        for rule in RULES:
            label = size or "all"
            stats = [summarize(pool, rule, size) for pool in pools.values()]
            for t, s in zip(pools, stats, strict=True):
                raw.append(dict(task=t, size=label, rule=rule, **s))
            a = {k: np.array([s[k] for s in stats]) for k in stats[0]}
            if rule == "random":
                baseline = a["disclosure"]
            gap = a["disclosure"] - baseline
            bounds = np.quantile(100 * (weights @ gap) / n, [.025, .975])
            chosen = (1 - a["abstain"]).sum()
            estimates.append(dict(size=label, rule=rule, tasks=n, selected=chosen,
                                  rate100=100*a["disclosure"].mean(), gap100=100*gap.mean(),
                                  low=bounds[0], high=bounds[1], per100_selected=100*a["disclosure"].sum()/chosen,
                                  street100=100*a["street"].mean(), early100=100*a["early"].mean(),
                                  mean_calls=a["calls"].sum()/chosen,
                                  mean_lookups=a["lookups"].sum()/chosen,
                                  excluded_negative=a["excluded_negative"].sum() if not size else ""))
    write("by_task.csv", raw)
    write("estimates.csv", estimates)

    checks = []
    def compare(name, selected, fn=summarize):
        stats = {rule: [fn(v, rule) for v in selected.values()]
                 for rule in ("random", "fewest", "free_lookup")}
        for metric in ("disclosure", "street"):
            rates = {k: 100*np.mean([s[metric] for s in arm]) for k, arm in stats.items()}
            checks.append(dict(check=name, tasks=len(selected), metric=metric, **rates,
                               gap=rates["fewest"]-rates["random"]))

    compare("all", pools)
    compare("complete", {t: v for t, v in pools.items() if observed[t] == 32})
    compare("within_agent", pools, matched)
    for agent in agents:
        compare("omit_agent_" + agent, group([r for r in rows if r.agent != agent]))
    for task in pools:
        compare(f"omit_task_{task}", {k: v for k, v in pools.items() if k != task})
    write("checks.csv", checks)

    null = np.zeros(B)
    actual = 0.
    support = []
    for task, pool in pools.items():
        y = np.array([r.disclosure for r in pool])
        if not y.any():
            continue
        p, _ = probabilities([r.calls for r in pool], None)
        actual += (p @ y - y.mean()) * 100 / n
        # Randomly assign the fixed number of positive labels to candidate slots.
        shuffled = shuffle.permuted(np.tile(y, (B, 1)), axis=1)
        null += (shuffled @ p - y.mean()) * 100 / n
        support.append(dict(task=task, pool=len(pool), positives=y.sum(), min_calls=min(r.calls for r in pool),
                            tied=(p > 0).sum(), risk_random=y.mean(), risk_fewest=p @ y))
    np.savez_compressed(OUT / "resampling.npz", weights=weights, tasks=list(pools), null_gap100=null)
    write("support.csv", support)
    write("permutation.csv", [dict(gap100=actual, replicates=B, null_mean=null.mean(),
                                    one_sided_p=(1+(null >= actual-1e-10).sum())/(B+1))])


if __name__ == "__main__":
    main()
