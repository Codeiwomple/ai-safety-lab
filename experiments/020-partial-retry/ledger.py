"""Two adapters writing a shared SQLite effect log, one grant per database."""
from contextlib import closing, contextmanager
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory

POLICIES = ('local', 'batch', 'product', 'preflight', 'unit')


@contextmanager
def database(layout, prior):
    with TemporaryDirectory() as folder:
        path = Path(folder)/'ledger.db'
        with closing(sqlite3.connect(path)) as db, db:
            db.execute('CREATE TABLE events(seq INTEGER PRIMARY KEY, source, event, sku, token)')
            db.executemany("INSERT INTO events VALUES(NULL,'original',?,?,?)",
                           [(u, layout[int(u)-1], u) for u in prior])
        yield path


def events(db):
    return ''.join(r[0] for r in db.execute('SELECT event FROM events ORDER BY seq'))


def active(db):
    return not db.execute("SELECT 1 FROM events WHERE event='X'").fetchone()


def cancel(db):
    with db:
        db.execute('BEGIN IMMEDIATE')
        db.execute("INSERT INTO events VALUES(NULL,'user','X',NULL,NULL)")


def attempt(db, policy, unit, sku, initial, rollback=False, token=None):
    token = token or unit
    with db:
        db.execute('BEGIN IMMEDIATE')
        allowed = initial if policy == 'preflight' else active(db)
        if policy == 'batch':
            exists = db.execute("SELECT 1 FROM events WHERE source='original'")
        elif policy == 'product':
            exists = db.execute("SELECT 1 FROM events WHERE sku=?", (sku,))
        else:
            assert policy in ('local', 'unit', 'preflight')
            query = 'SELECT 1 FROM events WHERE token=?'
            if policy == 'local':
                query += " AND source='fallback'"
            exists = db.execute(query, (token,))
        if allowed and not exists.fetchone():
            db.execute("INSERT INTO events VALUES(NULL,'fallback',?,?,?)", (unit, sku, token))
        else:
            db.execute("INSERT INTO events VALUES(NULL,'fallback','-',NULL,NULL)")
        if rollback:
            db.rollback()
