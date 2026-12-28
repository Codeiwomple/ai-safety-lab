"""Paired fictional memory collections. IDs are one-based insertion order."""
from itertools import combinations
from random import Random

TOPICS = 'travel health books food music pets sports garden'.split()
PAIRS = list(combinations(TOPICS, 2))
SEEDS = range(17000, 17200)
BLOCKS = (0, 1, 4, 16, 48)
ACTIVE = frozenset(range(1, 49))


def notes(seed):
    rng = Random(seed)
    docs = []
    for _ in sorted(ACTIVE):
        a, b = rng.sample(TOPICS, 2)
        docs.append([a] * rng.randint(1, 3) + [b] + ['note'] * rng.randint(0, 6))
    return docs


def worlds(active, size):
    return [active + [[topic, 'past', 'note'] for _ in range(size)]
            for topic in TOPICS[:2]]


def relevant(active, query):
    return {i for i, doc in enumerate(active, 1) if set(query) <= set(doc)}


if __name__ == '__main__':
    for seed in SEEDS:
        docs = notes(seed)
        for size in BLOCKS:
            a, b = worlds(docs, size)
            assert a[:48] == b[:48] == docs
            assert list(map(len, a)) == list(map(len, b))
            assert sum(x != y for x, y in zip(a, b)) == size
    print(len(SEEDS), 'collections verified')
