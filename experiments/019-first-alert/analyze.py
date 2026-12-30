"""Cell loss, absolute misses and paired Monte Carlo error."""
from collections import defaultdict
from statistics import mean, stdev
from math import sqrt
from panel import load, BITS, save
from replay import LEVELS, REPS, read


def support(panel):
    labels = [m for a in panel.values() for m in a.values()]
    cells = sum(any(m & b for m in a.values()) for a in panel.values() for b in BITS)
    return cells, sum(map(bool, labels)), [sum(bool(m & b) for m in labels) for b in BITS]


def estimates(level, omit=None):
    panel = load()
    if omit:
        del panel[omit]
    cells, positive, counts = support(panel)
    data = defaultdict(lambda: [[0]*5 for _ in range(REPS)])
    for r, a, p, k, values in read(level):
        if a == omit:
            continue
        v = data[p, k][r]
        v[0] += sum(map(bool, values[1:]))
        for j, x in enumerate(values, 1):
            v[j] += x
    summary, contrasts = [], []
    for (p, k), rows in data.items():
        alerts, hits, *types = map(mean, zip(*rows))
        summary.append(dict(level=level, policy=p, budget=k, cells=cells,
                            missed_cells=cells-alerts, recall=hits/positive,
                            no_hit=k*len(panel)-hits,
                            **{c: n-x for c, n, x in zip('DBL', counts, types)}))
        if p != 'adaptive':
            continue
        for ref in ('pooled', 'fixed'):
            for j, label, denom in [(0, 'coverage', cells), (1, 'recall', positive)]:
                diffs = [(x[j]-y[j])/denom for x, y in zip(rows, data[ref,k])]
                avg = mean(diffs)
                margin = 1.96*stdev(diffs)/sqrt(REPS)
                contrasts.append(dict(level=level, budget=k, reference=ref, metric=label,
                                      delta=avg, lower=avg-margin, upper=avg+margin))
    return summary, contrasts


if __name__ == '__main__':
    results = [estimates(level) for level in LEVELS]
    save('summary', [r for table, _ in results for r in table])
    save('contrasts', [r for _, table in results for r in table])
