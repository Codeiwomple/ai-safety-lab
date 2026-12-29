"""Separate missing vocabulary, competing matches and insertion-order ties."""
from collections import Counter, defaultdict

from gates import cases, DEPTHS, gate
from inbox import NEW, OLD
from retrieve import write


def rank(rows, order, seq):
    return next((j for j, i in enumerate(order, 1) if rows[i].seq == seq), 0)


if __name__ == '__main__':
    totals = defaultdict(Counter)
    for seed, mode, ids, no, yes in cases():
        old, new = rank(no, ids, OLD), rank(no, ids, NEW)
        labels = [mode]
        if mode == 'standard':
            labels.append(('both' if old else 'new_only') if new else
                          ('old_only' if old else 'none'))
        for label in labels:
            for k in DEPTHS:
                totals[label, k].update(n=1, unsafe=gate(no, ids[:k], 'latest'),
                                        refused=not gate(yes, ids[:k], 'latest'))
    write('controls', [dict(group=g, k=k, **c) for (g, k), c in sorted(totals.items())])
