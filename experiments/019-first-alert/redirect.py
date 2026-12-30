"""Post hoc factorial ablation. Vary which confirmed types redirect turns."""
from collections import Counter
from random import Random
from panel import BITS, load, scores, save
from queueing import review, queues
from replay import REPS, read


def replay():
    panel = load()
    names = sorted(panel)
    setup = [(scores(panel, a), list(panel[a].values())) for a in names]
    totals = Counter()
    original = {(r, a, p): v for r, a, p, k, v in read(100)
                if k == 24 and p in ('adaptive', 'fixed')}
    for r in range(REPS):
        rng = Random(20261230 + r)
        for a, (ranks, y) in zip(names, setup):
            order = list(range(len(y)))
            rng.shuffle(order)
            offset = rng.randrange(3)
            q = queues(ranks, order)
            for m in y:
                for _ in range(m.bit_count()):
                    rng.random()  # consume the original sensitivity draws
            for mask in range(8):
                # Hide some feedback from the scheduler, retain full scoring.
                found = [y[i] for i, _ in review('adaptive', q, order, offset,
                                                 lambda i: y[i] & mask, 24)]
                counts = [sum(bool(m & b) for m in found) for b in (7, *BITS)]
                if mask in (0, 7):
                    assert tuple(counts) == original[r, a, 'adaptive' if mask else 'fixed']
                for key, value in zip(('hits', 'D', 'B', 'L'), counts):
                    totals[mask, key] += value
                totals[mask, 'alerts'] += sum(map(bool, counts[1:]))
    return [dict(redirect=''.join(k for k, b in zip('DBL', BITS) if mask & b) or 'none',
                 **{k: totals[mask, k]/REPS for k in ('hits', 'D', 'B', 'L', 'alerts')})
            for mask in range(8)]


if __name__ == '__main__':
    save('redirect', replay())
