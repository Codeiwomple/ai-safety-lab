"""Exploratory stress test. Hold corpus size fixed, vary changed fraction."""
from random import Random

from fixtures import notes, SEEDS, TOPICS, PAIRS
from replay import search, save


def run():
    out = []
    for seed in SEEDS:
        active = notes(seed)
        rng = Random(seed + 100000)
        base = [[rng.choice(TOPICS), 'past', 'note'] for _ in range(16)]
        for k in (0, 1, 4, 8, 16):
            a, b = [search(active + [[t, 'past', 'note']]*k + base[k:])[:len(PAIRS)]
                    for t in TOPICS[:2]]
            out.append(dict(seed=seed, changed_notes=k,
                            changed_first=sum(x[0][0] != y[0][0] for x, y in zip(a, b)),
                            changed_set=sum(set(x[0]) != set(y[0]) for x, y in zip(a, b))))
    save('dilution', out)


if __name__ == '__main__':
    run()
