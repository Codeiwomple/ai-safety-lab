"""Paired cluster bootstrap. Recompute conditional denominators per draw."""
from collections import defaultdict
from random import Random
from statistics import quantiles

from fixtures import notes, relevant
from replay import records, save


def statistics(sample):
    n, first, changed, shared, isolated, eligible = map(sum, zip(*sample))
    return first/n, changed/n, (isolated-shared)/eligible


def estimate():
    blocks = defaultdict(lambda: [0]*6)
    for seed, size, q, p, a, b in records():
        if size != 16 or len(q) != 2 or p not in ('shared', 'isolated'):
            continue
        target = relevant(notes(seed), q)
        v = blocks[seed]
        if p == 'shared':
            v[0] += 1
            v[1] += a[:1] != b[:1]
            v[2] += set(a) != set(b)
            v[5] += 2*bool(target)
        v[3 if p == 'shared' else 4] += sum(r[0] in target for r in (a, b))
    rng = Random(20261228)
    data = list(blocks.values())
    draws = [statistics(rng.choices(data, k=len(data))) for _ in range(5000)]
    out = []
    for name, point, values in zip(('first', 'set_change', 'isolated_minus_shared_hit'),
                                   statistics(data), zip(*draws)):
        q = quantiles(values, n=40, method='inclusive')
        out.append(dict(metric=name, value=point, lower=q[0], upper=q[-1]))
    return out


if __name__ == '__main__':
    save('intervals', estimate())
