"""Paired rotations. Each output record is four unsigned bytes."""
import gzip
from random import Random
from panel import load, scores, BITS
from queueing import review, queues, POLICIES, BUDGETS

REPS = 1000
LEVELS = (100, 70)


def simulate(level, filename):
    panel = load()
    agents = sorted(panel)
    setup = [(scores(panel, a), list(panel[a].values())) for a in agents]
    with gzip.GzipFile(filename, 'wb', mtime=0, compresslevel=6) as f:
        for rep in range(REPS):
            rng = Random(20261230 + rep)
            chunk = bytearray()
            for ranks, y in setup:
                order = list(range(len(y)))
                rng.shuffle(order)
                offset = rng.randrange(3)
                q = queues(ranks, order)
                # Draw even for the ideal reviewer to preserve paired schedules.
                partial = [sum(b for b in BITS if b & m and rng.random() < .7) for m in y]
                observed = y if level == 100 else partial
                for policy in POLICIES:
                    hits = d = b = l = 0
                    for j, (_, m) in enumerate(review(policy, q, order, offset,
                                                     observed.__getitem__), 1):
                        hits += bool(m)
                        d += bool(m & 1)
                        b += bool(m & 2)
                        l += bool(m & 4)
                        if j in BUDGETS:
                            chunk.extend((hits, d, b, l))
            f.write(chunk)


def read(level):
    names = sorted(load())
    with gzip.open(f'counts{level}.bin.gz', 'rb') as f:
        for r in range(REPS):
            for a in names:
                for p in POLICIES:
                    for k in BUDGETS:
                        hits, d, b, l = f.read(4)
                        assert max(d, b, l) <= hits <= min(k, d+b+l)
                        yield r, a, p, k, (hits, d, b, l)
        assert not f.read(1)


if __name__ == '__main__':
    for level in LEVELS:
        simulate(level, f'counts{level}.bin.gz')
        print(level, sum(1 for _ in read(level)))
