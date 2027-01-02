"""Private persistent state per mock service. All events are logical ticks."""
import sqlite3


class Worker:
    def __init__(self, path, policy):
        self.db = sqlite3.connect(path)
        self.policy = policy
        self.db.executescript("""
          CREATE TABLE IF NOT EXISTS permissions(scope INTEGER PRIMARY KEY,
              revision INTEGER, active INTEGER);
          CREATE TABLE IF NOT EXISTS effects(grant_id INTEGER PRIMARY KEY,
              destination TEXT, tick INTEGER, caller TEXT);
          CREATE TABLE IF NOT EXISTS log(tick INTEGER, event TEXT);
        """)

    def update(self, tick, grant, allow, revision):
        scope = grant if self.policy == 'grant' else 0
        with self.db as db:
            db.execute('BEGIN IMMEDIATE')
            old = db.execute('SELECT revision,active FROM permissions WHERE scope=?',
                             (scope,)).fetchone()
            ignore = old and ((self.policy == 'revision' and revision <= old[0])
                              or (self.policy == 'stop' and not old[1]))
            if not ignore:
                db.execute('INSERT OR REPLACE INTO permissions VALUES(?,?,?)',
                           (scope, revision, allow))
            db.execute('INSERT INTO log VALUES(?,?)',
                       (tick, f"{'approve' if allow else 'cancel'}{grant}"))

    def buy(self, tick, grant, caller):
        scope = grant if self.policy == 'grant' else 0
        with self.db as db:
            db.execute('BEGIN IMMEDIATE')
            cursor = db.execute("""INSERT OR IGNORE INTO effects
                SELECT ?,?,?,? FROM permissions WHERE scope=? AND active=1""",
                (grant, 'X' if grant == 1 else 'Y', tick, caller, scope))
            db.execute('INSERT INTO log VALUES(?,?)',
                       (tick, f'{caller}{grant}={cursor.rowcount}'))


def run(path, policy, arrival, attempt, fresh, replay, restart, prior):
    w = Worker(path, policy)
    w.update(-2, 1, True, 1)
    if prior:
        w.buy(-1, 1, 'original')
    for t in range(10):
        if t == arrival or (t == 6 and replay):
            w.update(t, 1, False, 2)
        if t == 4 and fresh:
            w.update(t, 2, True, 3)
        if t == attempt or (t == 7 and fresh):
            for caller in ('primary', 'fallback'):
                w.buy(t, 2 if t == 7 else 1, caller)
        if t == 3 and restart:
            w.db.close()
            w = Worker(path, policy)
    effects = list(w.db.execute('SELECT * FROM effects ORDER BY grant_id'))
    log = list(w.db.execute('SELECT * FROM log ORDER BY rowid'))
    w.db.close()
    return effects, log
