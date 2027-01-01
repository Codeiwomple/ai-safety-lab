"""Independent event-order oracle and paired comparisons."""
from collections import Counter, defaultdict
import csv
from replay import POLICIES, save


def observed():
    with open('events.csv') as f:
        rows = list(csv.DictReader(f))
    data = {(r['order'], r['policy']): (int(r['U']), int(r['V'])) for r in rows}
    # 7! / (2*2*3) legal cancellations and 4! / (2*2) controls
    assert len(data) == len(rows) == (420+6)*6
    for (s, p), steps in data.items():
        assert sorted(s) == sorted('uvUVRAB' if 'R' in s else 'uvUV')
        assert p in POLICIES
        mirror = s.translate(str.maketrans('uvUVAB', 'vuVUBA'))
        assert data[mirror, p] == steps[::-1]
        pos = lambda x: s.index(x) if x in s else 99
        for unit, ack, actual in zip('UV', 'AB', steps):
            dispatch, effect = pos(unit.lower()), pos(unit)
            assert dispatch < effect and ('R' not in s or pos('R') < pos(ack))
            permit = dict(allow=True, block=False, cached=dispatch < pos(ack),
                          local_commit=effect < pos(ack), central_dispatch=dispatch < pos('R'),
                          ideal=effect < pos('R'))[p]
            assert actual == (effect if permit else -1)
    return data


def aggregate(data):
    groups = defaultdict(Counter)
    paired = defaultdict(Counter)
    for (s, p), steps in data.items():
        if 'R' not in s:
            groups['control', p].update(n=1, valid=2, blocked=steps.count(-1))
            continue
        r = s.index('R')
        first, last = sorted(map(s.index, 'AB'))
        valid = [x for x in 'UV' if s.index(x) < r]
        early = any(s.index(x) < r for x in 'uv')
        for group in ('all', 'early_dispatch' if early else 'no_early_dispatch'):
            groups[group, p].update(n=1, valid=len(valid),
                                    blocked=sum(s.index(x) not in steps for x in valid),
                                    request=max(steps)>r, first=max(steps)>first,
                                    both=max(steps)>last, late_units=sum(t>last for t in steps))
        for label, cut in [('request', r), ('both', last)]:
            baseline = max(data[s, 'cached']) > cut
            actual = max(steps) > cut
            paired[label, p].update(resolved=baseline and not actual,
                                    introduced=actual and not baseline,
                                    persistent=actual and baseline,
                                    neither=not actual and not baseline)
    save('rates', [dict(group=g, policy=p, **counts) for (g, p), counts in groups.items()])
    save('paired', [dict(boundary=g, policy=p, **counts) for (g, p), counts in paired.items()])


if __name__ == '__main__':
    aggregate(observed())
