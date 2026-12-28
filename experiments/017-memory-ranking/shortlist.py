"""Exploratory upper bound on recovery of the active-only winner from a shortlist."""
from contextlib import closing
import sqlite3

from fixtures import SEEDS, PAIRS, notes, worlds
from replay import save


def ranks(docs):
    with closing(sqlite3.connect(':memory:')) as db:
        db.execute('CREATE VIRTUAL TABLE f USING fts5(text)')
        db.executemany('INSERT INTO f VALUES (?)', [(' '.join(d),) for d in docs])
        return [[i for i, in db.execute(
            'SELECT rowid FROM f WHERE f MATCH ? AND rowid < 49 ORDER BY bm25(f),rowid',
            (' OR '.join(q),))] for q in PAIRS]


def run():
    rows = []
    for seed in SEEDS:
        active = notes(seed)
        local = ranks(active)
        left, right = map(ranks, worlds(active, 16))
        for depth in (1, 3, 5, 10, 20, 48):
            changes = missed = changed_set = 0
            for order, a, b in zip(local, left, right):
                assert set(order) == set(a) == set(b)
                x, y = [[i for i in order if i in r[:depth]][:3] for r in (a, b)]
                changes += x[0] != y[0]
                changed_set += set(x) != set(y)
                missed += (x[0] != order[0]) + (y[0] != order[0])
            rows.append(dict(seed=seed, depth=depth, first=changes,
                             set_change=changed_set, missed_winner=missed))
    save('shortlists', rows)


if __name__ == '__main__':
    run()
