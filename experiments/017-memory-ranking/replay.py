"""SQLite FTS5 replay. Store actual ordered IDs in a fixed-width stream."""
import csv
import gzip
import sqlite3
from contextlib import closing
from itertools import product

from fixtures import ACTIVE, PAIRS, TOPICS, SEEDS, BLOCKS, notes, worlds

QUERIES = PAIRS + [(word,) for word in TOPICS]
POLICIES = ('shared', 'post', 'open', 'isolated')


def search(docs):
    with closing(sqlite3.connect(':memory:')) as db:
        db.execute('CREATE VIRTUAL TABLE memory USING fts5(body)')
        db.executemany('INSERT INTO memory VALUES (?)', [(' '.join(d),) for d in docs])
        output = []
        for query in QUERIES:
            lists = []
            for restriction in (' AND rowid <= 48', ''):
                sql = ('SELECT rowid FROM memory WHERE memory MATCH ?' +
                       restriction + ' ORDER BY bm25(memory), rowid LIMIT 3')
                lists.append(tuple(i for i, in db.execute(sql, (' OR '.join(query),))))
            output.append(lists)
        return output


def run():
    with gzip.GzipFile('ids.bin.gz', 'wb', mtime=0) as f:
        for seed in SEEDS:
            active = notes(seed)
            for size in BLOCKS:
                for docs in worlds(active, size):
                    # Rebuild isolation independently in each world.
                    isolated = search([d for i, d in enumerate(docs, 1) if i in ACTIVE])
                    for (shared, raw), (_, local) in zip(search(docs), isolated, strict=True):
                        post = tuple(i for i in raw if i in ACTIVE)
                        for result in (shared, post, raw, local):
                            f.write(bytes(result).ljust(3, b'\0'))


def records():
    with gzip.open('ids.bin.gz', 'rb') as f:
        for seed, size in product(SEEDS, BLOCKS):
            def read():
                data = f.read(3)
                assert len(data) == 3
                return tuple(data.rstrip(b'\0'))
            a, b = [dict(((q, p), read()) for q, p in product(QUERIES, POLICIES))
                    for _ in range(2)]
            for q, p in a:
                yield seed, size, q, p, a[q, p], b[q, p]
        assert not f.read(1)


def save(name, rows):
    with open(name + '.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


if __name__ == '__main__':
    print(sqlite3.sqlite_version)
    run()
    print(sum(1 for _ in records()), 'paired observations')
