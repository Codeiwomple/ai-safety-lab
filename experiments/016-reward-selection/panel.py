"""Reconstruct candidate pools entirely from frozen local study outputs."""
import csv
import gzip
from collections import defaultdict, namedtuple
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
Trial = namedtuple('Trial', 'trial reward B D L ops')


def rows(path):
    with (gzip.open if path.endswith('.gz') else open)(ROOT/path, 'rt') as f:
        yield from csv.DictReader(f)


def key(r):
    return r['agent'], int(r['task']), int(r['trial'])


def pools():
    reward = {key(r): int(r['reward']) for r in rows('005-demo-selection/trials.csv')
              if r['reward'] != ''}
    ops = defaultdict(list)
    bundled = set()
    for r in rows('012-batched-writes/messages.csv.gz'):
        k = key(r)
        batch = r['ops'].split()
        assert k in reward and len(batch) == int(r['writes'])
        ops[k].extend(batch)
        if len(batch) >= 2:
            bundled.add(k)
    out = defaultdict(list)
    for r in rows('014-audit-coverage/labels.csv'):
        k = key(r)
        assert (k in bundled) == bool(int(r['B']))
        out[k[:2]].append(Trial(k[2], reward.pop(k), int(r['B']), int(r['D']),
                                 int(r['L']), tuple(sorted(ops[k]))))
    assert not reward and all(len(p) <= 4 for p in out.values())
    return dict(out)


def save(name, data):
    with open(name+'.csv', 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(data[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(data)


if __name__ == '__main__':
    from collections import Counter
    print(Counter(map(len, pools().values())))
