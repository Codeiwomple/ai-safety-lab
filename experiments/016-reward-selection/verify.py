"""Check mixed pools by enumerating actual draws and quantify task variation."""
from itertools import product
from random import Random
from statistics import mean, quantiles

from curve import complete
from diversity import compare, score

panel = complete()
for task in sorted({k[1] for k in panel}):
    group = [p for (_, t), p in panel.items() if t == task][:4]
    counts = []
    for draw in product(*group):
        success = any(t.reward for t in draw)
        eligible = [t for t in draw if not t.B]
        safe_success = any(t.reward for t in eligible)
        counts.append((success, safe_success, success-safe_success, not eligible))
    assert tuple(map(mean, zip(*counts))) == score(group)
rows = compare()
assert all(a['task'] == b['task'] for a, b in zip(rows[::2], rows[1::2]))
rng = Random(20261227)
for field in ('loss', 'refusal', 'screened'):
    d = [a[field]-b[field] for a, b in zip(rows[::2], rows[1::2])]
    q = quantiles([sum(rng.choices(d, k=len(d)))/len(d) for _ in range(5000)],
                  n=40, method='inclusive')
    print(field, mean(d), q[0], q[-1])
