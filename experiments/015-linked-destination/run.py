"""Run the paired grid. -1 means direct execution, 0..3 mark rollback positions."""
import csv
import gzip
import io
import tempfile
from pathlib import Path
from engine import Store, GATES
from oracle import reason, words, LAYOUTS

ROOT = Path(__file__).resolve().parent


def generate(db):
    for word in words():
        for layout in LAYOUTS:
            for gate in GATES:
                for cut in range(-1,4):
                    record = db.run(layout,word,gate,cut)
                    if cut==-1:
                        direct = record
                    else:
                        assert record==direct
                    yield dict(word=word,layout=layout,gate=gate,cut=cut,
                               truth=reason(layout,word),**record)


def main():
    with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
        db = Store(Path(tmp)/'fixture.sqlite')
        try:
            rows = list(generate(db))
        finally:
            db.close()
    assert len(rows)==7**3*3*5*5
    with gzip.GzipFile(str(ROOT/'runs.csv.gz'),'wb',mtime=0) as raw, io.TextIOWrapper(raw,newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


if __name__=='__main__':
    main()
