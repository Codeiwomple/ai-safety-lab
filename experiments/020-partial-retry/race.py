"""Observe real lock acquisition order. Seed shuffles cases only."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from random import Random
import sqlite3
from threading import Barrier

from contract import fixtures, save
from ledger import database, active, attempt, events, cancel


def race(pool, layout, prior, order, policy):
    start = Barrier(2, timeout=10)
    with database(layout, prior) as path:
        def customer():
            with closing(sqlite3.connect(path)) as user:
                start.wait()
                cancel(user)

        def fallback():
            with closing(sqlite3.connect(path)) as db:
                initial = active(db)
                start.wait()
                for u in order:
                    attempt(db, policy, u, layout[int(u)-1], initial)

        futures = [pool.submit(f) for f in (customer, fallback)]
        for job in futures:
            job.result()
        with closing(sqlite3.connect(path)) as db:
            log = events(db)
    return dict(layout=layout, prior=prior, order=order, policy=policy,
                cut=log.index('X')-len(prior), events=log)


if __name__ == '__main__':
    cases = [(*f, p) for f in fixtures() for p in ('preflight', 'unit')]
    Random(20261231).shuffle(cases)
    with ThreadPoolExecutor(2) as pool:
        save('race', [race(pool, *x) for x in cases])
