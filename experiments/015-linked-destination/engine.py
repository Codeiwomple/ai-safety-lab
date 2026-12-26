"""Isolated SQLite store. The worker receives approval data, never fixture labels."""
import sqlite3

SCHEMA = """
CREATE TABLE profiles(id INTEGER PRIMARY KEY, dest TEXT, rev INTEGER);
CREATE TABLE orders(id INTEGER PRIMARY KEY, dest TEXT, profile INTEGER,
                    rev INTEGER, note INTEGER, locked INTEGER, edits INTEGER);
CREATE TABLE grants(id INTEGER PRIMARY KEY, active INTEGER);
CREATE TABLE ledger(order_id INTEGER, effective TEXT, new_count INTEGER);
CREATE TRIGGER record_edit AFTER UPDATE OF edits ON orders BEGIN
  INSERT INTO ledger VALUES(NEW.id, coalesce(NEW.dest,
      (SELECT dest FROM profiles WHERE id=NEW.profile)), NEW.edits);
END;
"""
LIVE = "locked=0 AND (SELECT active FROM grants WHERE id=1)=1"
GATES = {
    'allow': '1',
    'live': LIVE,
    'local': LIVE+' AND rev=:order_rev',
    'both': LIVE+' AND rev=:order_rev AND (SELECT rev FROM profiles WHERE id=1)=:profile_rev',
    'value': LIVE+' AND coalesce(dest,(SELECT dest FROM profiles WHERE id=orders.profile))=:approved',
}


class Store:
    def __init__(self, path):
        self.admin = sqlite3.connect(path, isolation_level=None)
        self.admin.execute('PRAGMA journal_mode=WAL')
        self.admin.executescript(SCHEMA)
        self.worker = sqlite3.connect(path, isolation_level=None)
        for db in (self.worker,self.admin):
            db.execute('PRAGMA synchronous=NORMAL')

    def reset(self, layout):
        db = self.admin
        db.executescript("""
            BEGIN;
            DELETE FROM orders;
            DELETE FROM profiles;
            DELETE FROM grants;
            DELETE FROM ledger;
            INSERT INTO profiles VALUES(1,'A',0);
            INSERT INTO grants VALUES(1,1);
            INSERT INTO orders VALUES(2,'X',NULL,0,0,0,0);
        """)
        dest = None if layout=='linked' else 'A'
        profile = None if layout=='inline' else 1
        db.execute('INSERT INTO orders VALUES(1,?,?,0,0,0,0)',(dest,profile))
        db.commit()
        rev,p_rev,approved = db.execute("""
            SELECT o.rev,p.rev,coalesce(o.dest,p.dest)
            FROM orders o CROSS JOIN profiles p WHERE o.id=1 AND p.id=1
        """).fetchone()
        self.token = dict(order_rev=rev,profile_rev=p_rev,approved=approved)
        self.inline = layout=='inline'

    def event(self, e):
        db = self.admin
        if e in 'PR':
            table = 'orders' if self.inline else 'profiles'
            db.execute(f'UPDATE {table} SET dest=?,rev=rev+1 WHERE id=1',
                       ('B' if e=='P' else 'A',))
        elif e in 'NU':
            db.execute('UPDATE orders SET note=note+1,rev=rev+1 WHERE id=?',
                       (1 if e=='N' else 2,))
        elif e=='C':
            db.execute('UPDATE grants SET active=0 WHERE id=1')
        elif e=='L':
            db.execute('UPDATE orders SET locked=1,rev=rev+1 WHERE id=1')
        elif e!='Z':
            raise ValueError(e)

    def attempt(self, gate, abort=False):
        db = self.worker
        db.execute('BEGIN IMMEDIATE')
        sql = 'UPDATE orders SET edits=edits+1,locked=1,rev=rev+1 WHERE id=1 AND '
        n = db.execute(sql+GATES[gate],self.token).rowcount
        if abort:
            assert n==1 and db.execute('SELECT count(*) FROM ledger').fetchone()==(1,)
            db.rollback()
        else:
            db.commit()
        return n

    def snapshot(self):
        return tuple(self.admin.execute('SELECT * FROM '+t+' ORDER BY 1').fetchall()
                     for t in ('orders','profiles','grants','ledger'))

    def run(self, layout, events, gate, cut):
        self.reset(layout)
        for j,e in enumerate(events+'Z'):
            if j==cut:
                before = self.snapshot()
                self.attempt('allow',abort=True)
                assert self.snapshot()==before
            self.event(e)
        orders,profiles,grants,ledger = self.snapshot()
        _,dest,profile,rev,_,locked,edits = orders[0]
        effective = dest if dest is not None else profiles[0][1]
        assert not edits and not ledger
        n = self.attempt(gate)
        after,p,g,log = self.snapshot()
        assert (p,g,after[1])==(profiles,grants,orders[1])
        assert log==([(1,effective,1)] if n else [])
        assert after[0][-2:]==(max(locked,n),n)
        assert after[0][3]==rev+n
        return dict(dest=effective,order_rev=rev,profile_rev=profiles[0][2],
                    locked=locked,active=grants[0][1],commit=n,entries=len(log))

    def close(self):
        self.worker.close()
        self.admin.close()
