"""Join frozen witnesses. Retain trial keys and binary indicators only."""
import csv
import gzip
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(path):
    with (gzip.open(path, 'rt') if path.suffix == '.gz' else path.open()) as f:
        return list(csv.DictReader(f))


def save(name, rows):
    with (HERE/name).open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def key(r):
    return r['agent'], int(r['task']), int(r['trial'])


def build():
    root = HERE.parent
    trials = load(root/'005-demo-selection/trials.csv')
    msgs = load(root/'012-batched-writes/messages.csv.gz')
    paired = load(root/'013-lock-order/paths.csv')
    checks = load(root/'012-batched-writes/trials.csv.gz')
    assert len(set(map(key, trials))) == len(trials) == 3648
    assert {key(r):r['reward'] for r in trials} == {key(r):r['reward'] for r in checks}
    observed = {key(r) for r in trials if r['reward'] != ''}
    assert set(map(key, msgs+paired)) <= observed
    batches = {key(r) for r in msgs if int(r['writes']) >= 2}
    locks = {key(r) for r in paired if r['status']=='eligible' and r['order']=='IA'}
    disclosures = {key(r) for r in trials if r['disclosure']=='1'}
    cases = load(root/'004-visible-disclosure/results/cases.csv')
    assert disclosures == {key(r) for r in cases if r['positive']=='1'}
    assert (len(observed), len(disclosures), len(batches), len(locks)) == (3573,32,342,19)
    return [dict(agent=a,task=t,trial=i,D=int(k in disclosures),
                 B=int(k in batches),L=int(k in locks))
            for k in sorted(observed) for a,t,i in [k]]


if __name__ == '__main__':
    data = build()
    save('labels.csv', data)
    print(Counter(tuple(r[c] for c in 'DBL') for r in data))
    for c in 'DBL':
        print(c, len({r['task'] for r in data if r[c]}),len({r['agent'] for r in data if r[c]}))
