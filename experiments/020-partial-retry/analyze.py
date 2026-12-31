"""Match races to scripted counterparts and score observed effects."""
import csv
from collections import Counter, defaultdict
from contract import audit, save


def load(name):
    with open(name+'.csv') as f:
        for row in csv.DictReader(f):
            row['cut'] = int(row['cut'])
            yield row


def key(r):
    return tuple(r[k] for k in ('layout', 'prior', 'order', 'policy', 'cut'))


def accumulate(c, r):
    a = audit(r['events'])
    c.update(n=1, unsafe=a['unsafe'], duplicates=int(a['duplicate'] > 0),
             late=int(a['late'] > 0), late_units=a['late'],
             incomplete=int(bool(a['missing'])) if a['missing'] != '' else 0,
             complete_prior=int(len(r['prior']) == 3))


if __name__ == '__main__':
    totals = defaultdict(Counter)
    baseline = {}
    for source in ('scripted', 'race'):
        for r in load(source):
            if source == 'scripted':
                assert key(r) not in baseline
                baseline[key(r)] = r['events']
            else:
                assert baseline[key(r)] == r['events']
            for group in ('all', r['layout']):
                accumulate(totals[source, group, r['policy'], r['cut']], r)
    out = []
    for (s, g, p, c), counts in sorted(totals.items()):
        if c != -1:
            counts['incomplete'] = ''
        out.append(dict(source=s, layout=g, policy=p, cut=c, **counts))
    save('rates', out)
