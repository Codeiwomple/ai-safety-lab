"""Keep the two depth decisions together when estimating uncertainty."""
import csv
from random import Random
from statistics import quantiles

from retrieve import write


def contrast(rows, field, rng):
    pairs = [(d[2][field], d[8][field]) for d in rows]
    changes = [b-a for a, b in pairs]
    n = len(changes)
    samples = [sum(rng.choices(changes, k=n))/n for _ in range(5000)]
    q = quantiles(samples, n=40, method='inclusive')
    return dict(metric=field, n=n, introduced=pairs.count((0, 1)),
                resolved=pairs.count((1, 0)), persistent=pairs.count((1, 1)),
                neither=pairs.count((0, 0)), delta=sum(changes)/n,
                lower=q[0], upper=q[-1])


if __name__ == '__main__':
    with open('decisions.csv') as f:
        groups = {}
        for row in csv.DictReader(f):
            groups.setdefault(row['seed'], {})[int(row['k'])] = {
                k: int(v) for k, v in row.items()}
    assert len(groups) == 500
    write('paired', [contrast(groups.values(), field, Random(20261229))
                     for field in ('false_allow', 'false_deny')])
