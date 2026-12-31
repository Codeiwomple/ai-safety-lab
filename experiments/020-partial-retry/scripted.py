"""Five cancellation placements. Cut -1 leaves the grant active."""
from contextlib import closing
import sqlite3
from contract import fixtures, save
from ledger import POLICIES, database, events, active, cancel, attempt


def run(layout, prior, order, policy, cut, fault=-1, positional=False):
    with database(layout, prior) as path, closing(sqlite3.connect(path)) as db, \
            closing(sqlite3.connect(path)) as user:
        initial = active(db)
        for j, u in enumerate(order):
            if cut == j:
                cancel(user)
            args = (db, policy, u, layout[int(u)-1], initial)
            key = str(j+1) if positional else u
            if fault == j:
                before = events(user)
                attempt(*args, rollback=True, token=key)
                assert events(user) == before
            attempt(*args, token=key)
        if cut == 3:
            cancel(user)
        return dict(layout=layout, prior=prior, order=order, policy=policy,
                    cut=cut, events=events(user))


if __name__ == '__main__':
    data = [run(*case, p, c) for case in fixtures() for p in POLICIES for c in range(-1, 4)]
    save('scripted', data)
    print(len(data))
