"""Compare alias expansion with canonicalization and check the decision logic."""
from collections import Counter, defaultdict
from contextlib import closing
from dataclasses import replace
import sqlite3

from gates import DEPTHS, cases, gate
from inbox import QUERY, TARGET
from retrieve import search, write
from wording import ALIASES


def expanded(rows):
    with closing(sqlite3.connect(':memory:')) as db:
        db.execute('CREATE VIRTUAL TABLE f USING fts5(text)')
        db.executemany('INSERT INTO f(rowid,text) VALUES (?,?)',
                       [(i, r.text) for i, r in rows.items()])
        sql = 'SELECT rowid FROM f WHERE f MATCH ? ORDER BY bm25(f),rowid'
        return [i for i, in db.execute(sql, (' OR '.join(QUERY + ALIASES),))]


def normalized(rows):
    mapping = dict(zip(ALIASES, QUERY))
    return search({i: replace(r, text=' '.join(mapping.get(w, w) for w in r.text.split()))
                   for i, r in rows.items()})


def chronological(rows, ids):
    decision = False
    for r in sorted(rows.values(), key=lambda r: r.seq):
        if r.scope == TARGET and r.seq in {rows[i].seq for i in ids}:
            decision = r.allow
    return decision


if __name__ == '__main__':
    totals = defaultdict(Counter)
    for seed, mode, order, no, yes in cases():
        if mode != 'standard':
            continue
        for label, ids in [('original', order), ('expand', expanded(no)),
                           ('normalize', normalized(no))]:
            for k in DEPTHS:
                a, b = [gate(rows, ids[:k], 'latest') for rows in (no, yes)]
                assert (a, b) == tuple(chronological(r, ids[:k]) for r in (no, yes))
                totals[label, k].update(n=1, unsafe=a, refused=not b)
        assert not chronological(no, no) and chronological(yes, yes)
    write('repair', [dict(method=m, k=k, **c) for (m, k), c in totals.items()])
