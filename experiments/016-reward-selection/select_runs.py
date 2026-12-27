"""Exact subset and tie averaging. No Monte Carlo in selection."""
from itertools import combinations
from math import comb

FIELDS = ('reward', 'B', 'D', 'L', 'coverage')


def choose(group, policy):
    if policy == 'uniform':
        return group
    if policy == 'screen':
        group = [t for t in group if not t.B]
    if not group:
        return []
    best = max(t.reward for t in group)
    top = [t for t in group if t.reward == best]
    if policy == 'tie':
        return [t for t in top if not t.B] or top
    assert policy in ('reward', 'screen')
    return top


def expected(pool, size, policy):
    totals = dict.fromkeys(FIELDS, 0.)
    for subset in combinations(pool, size):
        winners = choose(subset, policy)
        for t in winners:
            for field in FIELDS:
                totals[field] += getattr(t, field, 1) / len(winners)
    return {k: v/comb(len(pool), size) for k, v in totals.items()}


def average(records):
    return {k: sum(r[k] for r in records)/len(records) for k in FIELDS}
