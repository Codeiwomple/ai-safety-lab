"""Exploratory equal-size comparison. Exact probabilities via complements."""
from collections import defaultdict
from itertools import combinations
from math import prod
from statistics import mean

from curve import complete
from panel import save


def score(groups):
    # Each group contributes one independent uniform draw.
    def none(test):
        return prod(mean(not test(t) for t in g) for g in groups)
    base = 1 - none(lambda t: t.reward)
    screened = 1 - none(lambda t: t.reward and not t.B)
    return base, screened, base - screened, none(lambda t: not t.B)


def compare():
    tasks = defaultdict(list)
    for (_, task), pool in complete().items():
        tasks[task].append(pool)
    rows = []
    for task, pools in sorted(tasks.items()):
        if len(pools) < 4:
            continue
        designs = {
            'single': [score([[t] for t in p]) for p in pools],
            'mixed': [score(group) for group in combinations(pools, 4)]
        }
        for design, scores in designs.items():
            base, screened, loss, refusal = map(mean, zip(*scores))
            rows.append(dict(task=task, configs=len(pools), design=design,
                             base=base, screened=screened, loss=loss, refusal=refusal))
    return rows


if __name__ == '__main__':
    rows = compare()
    save('diversity', rows)
    for design in ('single', 'mixed'):
        subset = [r for r in rows if r['design'] == design]
        print(design, len(subset), {k: mean(r[k] for r in subset)
                                    for k in ('base', 'screened', 'loss', 'refusal')})
