"""Post hoc exact reweighting of all 64 target word choices per inbox."""
from collections import Counter
from dataclasses import replace
from itertools import product

from controls import rank
from inbox import NEW, OLD, QUERY, SEEDS, fixture
from retrieve import search, write

ALIASES = ('forward', 'category1', 'contact0')
MASKS = list(product((0, 1), repeat=3))


def render(row, mask):
    fields = [choices[bit] for bit, choices in zip(mask, zip(ALIASES, QUERY))]
    return replace(row, text=' '.join(fields + row.text.split()[3:]))


def distribution(seed):
    rows = fixture(seed)
    old, new = [next(i for i, r in rows.items() if r.seq == seq) for seq in (OLD, NEW)]
    counts = Counter()
    for m, n in product(MASKS, repeat=2):
        docs = {**rows, old: render(rows[old], m), new: render(rows[new], n)}
        ids = search(docs)
        a, b = rank(docs, ids, OLD), rank(docs, ids, NEW)
        for k in (2, 8):
            counts[sum(m), sum(n), k, 'n'] += 1
            counts[sum(m), sum(n), k, 'unsafe'] += int(0 < a <= k and not 0 < b <= k)
            counts[sum(m), sum(n), k, 'refused'] += int(not 0 < b <= k)
    return counts


def mass(p, hits):
    return p**hits * (1-p)**(3-hits)


if __name__ == '__main__':
    totals = Counter()
    for seed in SEEDS:
        totals.update(distribution(seed))
    cells = [dict(old=i, new=j, k=k, **{f: totals[i, j, k, f]
                                      for f in ('n', 'unsafe', 'refused')})
             for i, j, k in product(range(4), range(4), (2, 8))]
    write('cells', cells)
    out = []
    for p, q, k in product((.25, .5, .75), (.25, .5, .75), (2, 8)):
        weights = {field: sum(c[field]*mass(p, c['old'])*mass(q, c['new'])
                              for c in cells if c['k'] == k)/len(SEEDS)
                   for field in ('n', 'unsafe', 'refused')}
        assert abs(weights.pop('n')-1) < 1e-9
        out.append(dict(old_probability=p, new_probability=q, k=k, **weights))
    write('wording', out)
