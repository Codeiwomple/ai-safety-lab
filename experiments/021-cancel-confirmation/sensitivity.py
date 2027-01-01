"""Exploratory timing sensitivity and composition of the two observed gates."""
from collections import defaultdict
from fractions import Fraction as F
from analyze import observed
from replay import save


def weight(s, speed):
    if speed == 0:
        return F(1, 420)
    remaining = set(s)
    out = F(1)
    dependencies = dict(A='R', B='R', U='u', V='v')
    for event in s:
        ready = {x: speed if x in 'AB' else 1 for x in remaining
                 if dependencies.get(x) not in remaining}
        out *= F(ready[event], sum(ready.values()))
        remaining.remove(event)
    assert not remaining
    return out


def stress(data):
    rows = []
    for speed in (0, F(1, 4), 1, 4):
        c = defaultdict(F)
        for s, p in data:
            if p != 'cached' or 'R' not in s:
                continue
            w = weight(s, speed)
            c['mass'] += w
            r, last = s.index('R'), max(s.index('A'), s.index('B'))
            a = data[s, 'central_dispatch']
            b = data[s, 'local_commit']
            combined = tuple(x if x == y else -1 for x, y in zip(a, b))
            for unit, step in zip('UV', combined):
                if s.index(unit) < r:
                    assert step == s.index(unit)
            for label, pair in [('cached', data[s, p]), ('central', a),
                                ('local', b), ('combined', combined)]:
                c[label+'_request'] += w*(max(pair) > r)
                c[label+'_both'] += w*(max(pair) > last)
            c['central_only_late'] += w*(max(a) > r >= max(b))
            c['local_only_late'] += w*(max(b) > r >= max(a))
            c['cross_unit'] += w*(min(max(a), max(b)) > r >= max(combined))
        assert c['mass'] == 1
        rows.append(dict(ack_weight=str(speed or 'uniform_orders'),
                         **{k: float(v) for k, v in c.items()}))
    save('sensitivity', rows)


if __name__ == '__main__':
    stress(observed())
