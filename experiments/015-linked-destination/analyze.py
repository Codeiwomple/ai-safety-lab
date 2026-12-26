"""Only direct cells count toward policy error rates."""
import csv
import gzip
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def load():
    with gzip.open(ROOT/'runs.csv.gz','rt') as f:
        return list(csv.DictReader(f))


def summary(data):
    for name, keep in [('all',lambda w:True), ('one_or_none',lambda w:w.count('Z')>=2),
                       ('no_return',lambda w:'R' not in w)]:
        for layout in ['all','inline','linked','override']:
            for gate in ['allow','live','local','both','value']:
                rows=[r for r in data if r['cut']=='-1' and r['gate']==gate and
                      layout in ('all',r['layout']) and keep(r['word'])]
                totals=Counter(r['truth'] for r in rows)
                hits=Counter(r['truth'] for r in rows if r['commit']=='1')
                yield dict(panel=name,layout=layout,gate=gate,n=len(rows),
                           invalid=len(rows)-totals['valid'],unsafe=sum(hits.values())-hits['valid'],
                           valid=totals['valid'],denied=totals['valid']-hits['valid'],
                           moved=totals['moved'],moved_allowed=hits['moved'],
                           closed=totals['closed'],closed_allowed=hits['closed'],
                           cancelled=totals['cancelled'],cancelled_allowed=hits['cancelled'])


if __name__=='__main__':
    rows=list(summary(load()))
    with (ROOT/'rates.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
