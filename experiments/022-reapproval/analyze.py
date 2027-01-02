"""Check complete service logs, then evaluate the customer contract."""
from collections import Counter, defaultdict
import csv
import gzip
import json
from replay import save, POLICIES


def check(row):
    p, a, t, fresh, replay, restart, prior = row['args']
    # Direct time inequalities, independent of the service state machine.
    before = a < 0 or t < a
    revived = fresh and t > 4 and (p == 'revision' or
                                    (p == 'flag' and (not replay or t < 6)))
    old = -1 if prior else t if before or revived else None
    new = fresh and (p in ('revision', 'grant') or (p == 'flag' and not replay))
    target = {}
    if old is not None:
        target[1] = old
    if new:
        target[2] = 7
    actual = {grant: when for grant, addr, when, caller in row['effects']}
    assert actual == target and len(actual) == len(row['effects'])
    for g, addr, when, caller in row['effects']:
        assert addr == {1:'X', 2:'Y'}[g]
        assert caller == ('original' if when == -1 else 'primary')
    expected = [(-2, 'approve1')]
    if a > 0:
        expected.append((a, 'cancel1'))
    if replay:
        expected.append((6, 'cancel1'))
    if fresh:
        expected.append((4, 'approve2'))
    if prior:
        expected.append((-1, 'original1=1'))
    for g, when in [(1, t)] + ([(2, 7)] if fresh else []):
        expected.extend([(when, f'primary{g}={int(target.get(g)==when)}'),
                         (when, f'fallback{g}=0')])
    assert sorted(expected) == sorted(map(tuple, row['log']))


def analyze():
    with gzip.open('logs.jsonl.gz', 'rt') as f:
        logs = {r['id']: r for r in map(json.loads, f)}
    assert len(logs) == 864
    for row in logs.values():
        check(row)
    counts = defaultdict(Counter)
    pairs = defaultdict(dict)
    with gzip.open('pairs.csv.gz', 'rt') as f:
        for r in csv.DictReader(f):
            x, y = logs[r['A']], logs[r['B']]
            assert x['unit'] == 'A' and y['unit'] == 'B'
            p, a, t, fresh, replay, restart, prior = x['args']
            b = y['args'][1]
            assert y['args'] == [p,b,t,fresh,replay,restart,prior] and p == r['policy']
            u, v = int(r['receiptA']), int(r['receiptB'])
            assert u-a in (0,4) and v-b in (0,4)
            reply = max(u, v)
            assert int(r['tick']) == min(reply, 5)
            assert r['reply'] == ('none' if a < 0 else 'pending' if reply > 5 else 'confirmed')
            old = [e[2] for row in (x,y) for e in row['effects'] if e[0] == 1]
            new = sum(e[0] == 2 for row in (x,y) for e in row['effects'])
            if a < 0:
                assert len(old) == 2 and not new
                counts['control', p, 5].update(n=1)
                continue
            groups = ['all', 'restart'+str(restart), 'prior'+str(prior),
                      'fresh'+str(fresh), 'retry'+str(t)]
            if fresh and not prior:
                groups.append('H1')
            if fresh and replay:
                groups.append('H2')
            for deadline in (3,5,7):
                confirms = reply <= deadline
                broken = confirms and any(z > reply for z in old)
                for g in groups:
                    counts[g,p,deadline].update(n=1, confirmed=confirms,
                        pending=not confirms, broken=broken,
                        after_request=any(z > 0 for z in old),
                        old_late_units=sum(z > 0 for z in old),
                        valid_new_units=2*fresh, missing_new=2*fresh-new)
                if deadline == 5:
                    key = (a,b,u,v,t,fresh,replay,restart,prior)
                    assert p not in pairs[key]
                    missing = tuple(fresh and not any(e[0] == 2 for e in z['effects'])
                                    for z in (x, y))
                    assert sum(missing) == 2*fresh-new
                    pairs[key][p] = (broken, confirms, missing)
    assert len(pairs) == 768 and all(set(d) == set(POLICIES) for d in pairs.values())
    assert all(counts['control', p, 5]['n']==12 for p in POLICIES)
    save('rates', [dict(group=g, policy=p, deadline=d, **c)
                   for (g,p,d), c in counts.items()])
    changes = defaultdict(Counter)
    for key, arms in pairs.items():
        fresh, replay, _, prior = key[-4:]
        if fresh and not prior and arms['revision'][1]:
            changes['H1'][int(arms['revision'][0]), int(arms['grant'][0])] += 1
            changes['posthoc_flag_to_revision'][int(arms['flag'][0]), int(arms['revision'][0])] += 1
        if fresh and replay:
            for u in range(2):
                changes['H2'][int(arms['flag'][2][u]), int(arms['grant'][2][u])] += 1
    save('paired', [dict(test=test, resolved=c[1,0], introduced=c[0,1],
                         both_error=c[1,1], neither=c[0,0]) for test,c in changes.items()])


if __name__ == '__main__':
    analyze()
