"""Independent no-hit probabilities for random and pooled policies."""
from math import comb
from panel import BITS, load, scores, save
from replay import read, REPS, BUDGETS


def miss(levels, y, bit, k):
    cutoff = sorted(levels, reverse=True)[k-1]
    if any(m & bit and s > cutoff for m, s in zip(y, levels)):
        return 0.
    tied = [m for m, s in zip(y, levels) if s == cutoff]
    left = k - sum(s > cutoff for s in levels)
    return comb(sum(not (m & bit) for m in tied), left)/comb(len(tied), left)


if __name__ == '__main__':
    panel = load()
    results = []
    for policy in ('uniform', 'pooled'):
        for k in BUDGETS:
            expected = 0
            for a in panel:
                y = list(panel[a].values())
                levels = scores(panel, a)[7] if policy == 'pooled' else [0]*len(y)
                expected += sum(miss(levels, y, bit, k) for bit in BITS
                                if any(m & bit for m in y))
            found = sum(sum(map(bool, v[1:])) for _, _, p, budget, v in read(100)
                        if p == policy and budget == k)
            results.append(dict(policy=policy, budget=k, exact=expected, simulated=15-found/REPS))
    save('exact', results)
