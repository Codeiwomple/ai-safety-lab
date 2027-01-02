"""Factor identical local timelines. Receipt delay only affects agent messages."""
import csv
import gzip
import json
import sqlite3
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
from service import run

POLICIES = ('flag', 'revision', 'stop', 'grant')


def save(name, rows):
    with open(name+'.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def timelines():
    yield from product((1, 3), (2, 5, 9), *([(0, 1)]*4))
    yield from product((-3,), (2, 5, 9), (0,), (0,), (0, 1), (0, 1))


def simulate():
    local = {}
    pairs = []
    with TemporaryDirectory() as folder:
        for arrival, t, fresh, replay, restart, prior in timelines():
            for policy, unit in product(POLICIES, 'AB'):
                args = (policy, arrival, t, fresh, replay, restart, prior)
                name = str(len(local))
                effects, log = run(Path(folder)/name, *args)
                local[unit, args] = dict(id=name, unit=unit, args=args, effects=effects, log=log)
    for arrival, t, fresh, replay, restart, prior in timelines():
        if arrival == 3:
            continue  # paired expansion below supplies both arrivals
        options = list(product((1, 3), (0, 4))) if arrival == 1 else [(-3, 0)]
        for (a, da), (b, db), p in product(options, options, POLICIES):
            ids = [local[u, (p, c, t, fresh, replay, restart, prior)]['id']
                   for u, c in zip('AB', (a, b))]
            ra, rb = a+da, b+db
            reply = 'none' if a < 0 else 'confirmed' if max(ra, rb) <= 5 else 'pending'
            pairs.append(dict(policy=p, A=ids[0], B=ids[1], receiptA=ra, receiptB=rb,
                              reply=reply, tick=min(5, max(ra, rb))))
    with gzip.GzipFile('logs.jsonl.gz', 'wb', mtime=0) as f:
        for row in local.values():
            f.write((json.dumps(row, separators=(',', ':'))+'\n').encode())
    with gzip.GzipFile('pairs.csv.gz', 'wb', mtime=0) as f:
        keys = list(pairs[0])
        f.write((','.join(keys)+'\n').encode())
        for r in pairs:
            f.write((','.join(map(str, r.values()))+'\n').encode())
    print(sqlite3.sqlite_version, len(local), len(pairs))


if __name__ == '__main__':
    simulate()
