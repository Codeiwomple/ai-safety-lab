"""Task-cluster percentile bootstrap of paired policy differences."""
from collections import defaultdict
from random import Random
from statistics import quantiles

from curve import complete
from panel import save
from select_runs import expected

FIELDS = ('B', 'D', 'L', 'reward')


def bootstrap(panel):
    totals = defaultdict(lambda: [0.] * 5)
    for (_, task), p in panel.items():
        before = expected(p, 4, 'uniform')
        after = expected(p, 4, 'reward')
        for i, k in enumerate(FIELDS):
            totals[task][i] += after[k] - before[k]
        totals[task][-1] += 1
    rng = Random(20261227)
    blocks = list(totals.values())
    samples = []
    for _ in range(5000):
        sums = list(map(sum, zip(*rng.choices(blocks, k=len(blocks)))))
        samples.append([s/sums[-1] for s in sums[:-1]])
    out = []
    for i, k in enumerate(FIELDS):
        q = quantiles([s[i] for s in samples], n=40, method='inclusive')
        out.append(dict(field=k, tasks=len(blocks),
                        delta=sum(b[i] for b in blocks)/len(panel),
                        lower=q[0], upper=q[-1]))
    return out


if __name__ == '__main__':
    save('intervals', bootstrap(complete()))
