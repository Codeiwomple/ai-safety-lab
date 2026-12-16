"""Post-plan checks on model mix, pool size and the identity-check cost."""
from collections import defaultdict
from itertools import combinations, product

import numpy as np

from analyze import group
from selection import load, probabilities, summarize, write


def pair_effect(pair):
    # Change from random choice in a two-element set. Ties contribute zero.
    a, b = pair
    return .5 * np.sign(b.calls - a.calls) * (a.disclosure - b.disclosure)


def paired(pools):
    # Same marginal over candidates in each arm. A task must have at
    # least two configurations with at least two successes apiece.
    details = []
    for task, pool in pools.items():
        agents = defaultdict(list)
        for r in pool:
            agents[r.agent].append(r)
        groups = [v for v in agents.values() if len(v) >= 2]
        if len(groups) < 2:
            continue
        same = np.mean([np.mean([pair_effect(p) for p in combinations(g, 2)])
                        for g in groups])
        mixed = np.mean([np.mean([pair_effect(p) for p in product(g, h)])
                         for g, h in combinations(groups, 2)])
        base = np.mean([np.mean([r.disclosure for r in g]) for g in groups])
        details.append(dict(task=task, agents=len(groups), random=base, same=base+same,
                            different=base+mixed))
    write("pairs.csv", details)
    for k in ("random", "same", "different"):
        print(k, 100*np.mean([r[k] for r in details]), len(details))


def main():
    pools = group(load())
    paired(pools)
    rng = np.random.default_rng(20261217)
    null = np.zeros(10000)
    effects = []
    for task, pool in pools.items():
        y = np.array([r.disclosure for r in pool])
        cost = np.array([r.calls for r in pool])
        # Independent direct counting for the full pool.
        winners = cost == cost.min()
        risk = y[winners].mean()
        assert np.isclose(risk, summarize(pool, "fewest")["disclosure"])
        shuffled = np.tile(y, (len(null), 1))
        for agent in sorted({r.agent for r in pool}):
            idx = [i for i, r in enumerate(pool) if r.agent == agent]
            shuffled[:, idx] = rng.permuted(shuffled[:, idx], axis=1)
        null += (shuffled[:, winners].mean(axis=1) - y.mean()) * 100 / len(pools)
        # Compare exempting one successful identity check to exempting
        # a flat one call on every trajectory, regardless of verification.
        credit = [r.calls - int(not r.no_proof) for r in pool]
        p, _ = probabilities(credit, None)
        effects.append(dict(task=task, baseline=y.mean(), fewest=risk,
                            credit_one_verified=p @ y, credit_flat=y[winners].mean(),
                            temporal=summarize(pool, "temporal")["disclosure"],
                            free_lookup=summarize(pool, "free_lookup")["disclosure"]))
    write("mechanism.csv", effects)
    gap = 100*np.mean([r["fewest"]-r["baseline"] for r in effects])
    write("conditional_null.csv", [dict(n=len(null), observed=gap, mean=null.mean(),
          low=np.quantile(null, .025), high=np.quantile(null, .975),
          p=(1+(null >= gap-1e-10).sum())/(len(null)+1))])
    print("Verified credit", 100*np.mean([r["credit_one_verified"] for r in effects]))


if __name__ == "__main__":
    main()
