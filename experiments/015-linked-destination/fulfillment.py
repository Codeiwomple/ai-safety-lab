"""Post-plan extension: change the profile after a valid item commit."""
import csv
from tempfile import TemporaryDirectory
from engine import Store
from run import ROOT
from oracle import LAYOUTS, words


def probe(db,layout,word):
    outcome=db.run(layout,word,'value',-1)
    if not outcome['commit']:
        return
    # Additional service promise: ship to the destination approved at commit.
    # Try an unrelated profile write and a move, each on a fresh database state.
    for change in ['control','move']:
        if change=='control':
            db.admin.execute("UPDATE profiles SET rev=rev+1 WHERE id=1")
        else:
            db.admin.execute("UPDATE profiles SET dest='B',rev=rev+1 WHERE id=1")
        live, frozen=db.admin.execute("""
          SELECT CASE WHEN o.dest IS NULL THEN p.dest ELSE o.dest END, l.effective
          FROM orders o LEFT JOIN profiles p ON o.profile=p.id
          JOIN ledger l ON l.order_id=o.id WHERE o.id=1 AND o.locked=1
        """).fetchone()
        yield dict(layout=layout,word=word,change=change,live_wrong=int(live!='A'),
                   pinned_wrong=int(frozen!='A'))
        if change=='control':
            assert db.run(layout,word,'value',-1)==outcome


if __name__=='__main__':
    with TemporaryDirectory(dir=ROOT) as tmp:
        db=Store(tmp+'/test.sqlite')
        try:
            rows=[r for layout in LAYOUTS for word in words() for r in probe(db,layout,word)]
        finally:
            db.close()
    with (ROOT/'fulfillment.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
