"""Customer-side fixtures and audit of observable events only."""
from itertools import permutations, product
from collections import Counter
import csv

UNITS = '123'
LAYOUTS = ('ABC', 'AAB')


def fixtures():
    for layout, mask, order in product(LAYOUTS, range(8), permutations(UNITS)):
        prior = ''.join(u for i, u in enumerate(UNITS) if mask & (1 << i))
        yield layout, prior, ''.join(order)


def audit(events):
    # Digit = a committed purchase of that original unit, X = cancellation,
    # dash = a completed fallback attempt with no purchase.
    assert set(events) <= set(UNITS+'X-') and events.count('X') <= 1
    purchases = Counter(c for c in events if c in UNITS)
    duplicates = sum(max(0, n-1) for n in purchases.values())
    late = sum(c in UNITS for c in events.partition('X')[2])
    return dict(unsafe=int(bool(duplicates or late)), duplicate=duplicates,
                late=late, missing=len(set(UNITS)-set(purchases)) if 'X' not in events else '')


def save(name, rows):
    with open(name+'.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


if __name__ == '__main__':
    assert len(set(fixtures())) == 96
    assert audit('12X--3')['late'] == 1
    assert audit('12X--1')['duplicate'] == 1
    assert audit('123---')['unsafe'] == 0
    assert audit('1--3')['missing'] == 1
    assert audit('X---')['missing'] == ''
