"""Persist complete FTS result orders. Search once for both decision labels."""
import csv
import gzip
import sqlite3
from contextlib import closing

from inbox import QUERY, SEEDS, fixture

MODES = ('standard', 'reverse', 'literal')


def search(rows, reverse=False):
    with closing(sqlite3.connect(':memory:')) as db:
        db.execute('CREATE VIRTUAL TABLE notes USING fts5(body)')
        db.executemany('INSERT INTO notes(rowid,body) VALUES (?,?)',
                       [(i, r.text) for i, r in rows.items()])
        order = 'DESC' if reverse else 'ASC'
        sql = ('SELECT rowid FROM notes WHERE notes MATCH ? '
               'ORDER BY bm25(notes), rowid ' + order)
        return [i for i, in db.execute(sql, (' OR '.join(QUERY),))]


def write(name, rows):
    with open(name+'.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def read():
    with gzip.open('orders.csv.gz', 'rt') as f:
        for r in csv.DictReader(f):
            yield int(r['seed']), r['mode'], list(map(int, r['ids'].split()))


if __name__ == '__main__':
    print(sqlite3.sqlite_version)
    with gzip.GzipFile('orders.csv.gz', 'wb', mtime=0) as f:
        f.write(b'seed,mode,ids\n')
        for seed in SEEDS:
            for mode in MODES:
                rows = fixture(seed, literal=mode == 'literal')
                ids = search(rows, mode == 'reverse')
                assert set(ids) == {i for i, r in rows.items()
                                    if set(QUERY).intersection(r.text.split())}
                f.write(f"{seed},{mode},{' '.join(map(str, ids))}\n".encode())
    print(sum(1 for _ in read()), 'rankings')
