"""Serial event scheduler, with a private SQLite database per service."""
import csv
import itertools
import sqlite3
from contextlib import closing

POLICIES = ('allow', 'block', 'cached', 'central_dispatch', 'local_commit', 'ideal')


def schedules():
    for events in ('uvUVRAB', 'uvUV'):
        for order in itertools.permutations(events):
            pos = order.index
            if pos('u') > pos('U') or pos('v') > pos('V'):
                continue
            if 'R' in order and pos('R') > min(pos('A'), pos('B')):
                continue
            yield ''.join(order)


def run(order, policy):
    with closing(sqlite3.connect(':memory:')) as left, closing(sqlite3.connect(':memory:')) as right:
        for db in (left, right):
            db.executescript("""
                CREATE TABLE grant_state(active INTEGER);
                INSERT INTO grant_state VALUES (1);
                CREATE TABLE worker(permitted INTEGER);
                CREATE TABLE purchase(step INTEGER);
            """)
        live = True
        for step, event in enumerate(order):
            if event == 'R':
                live = False
                continue
            db = left if event in 'uUA' else right
            with db:
                if event in 'AB':
                    db.execute('UPDATE grant_state SET active=0')
                elif event in 'uv':
                    if policy == 'central_dispatch':
                        db.execute('INSERT INTO worker VALUES (?)', (live,))
                    else:
                        db.execute('INSERT INTO worker SELECT active FROM grant_state')
                else:
                    db.execute('BEGIN IMMEDIATE')
                    if policy in ('cached', 'central_dispatch'):
                        db.execute('INSERT INTO purchase SELECT ? FROM worker WHERE permitted', (step,))
                    elif policy == 'local_commit':
                        db.execute('INSERT INTO purchase SELECT ? FROM grant_state WHERE active', (step,))
                    elif policy == 'allow' or (policy == 'ideal' and live):
                        db.execute('INSERT INTO purchase VALUES (?)', (step,))
                    else:
                        assert policy in ('block', 'ideal')
        return [db.execute('SELECT COALESCE(MAX(step),-1) FROM purchase').fetchone()[0]
                for db in (left, right)]


def save(name, rows):
    with open(name+'.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


if __name__ == '__main__':
    print(sqlite3.sqlite_version)
    rows = []
    for order in schedules():
        for policy in POLICIES:
            a, b = run(order, policy)
            rows.append(dict(order=order, policy=policy, U=a, V=b))
    save('events', rows)
    print(len(rows))
