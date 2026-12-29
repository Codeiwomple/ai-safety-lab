"""Synthetic permission ledger. Text is a search key, decisions are metadata."""
from dataclasses import dataclass, replace
from itertools import product
from random import Random

SEEDS = range(18000, 18500)
TOPICS = 'travel health budget work school home'.split()
NAMES = 'alex blair casey devon erin frank'.split()
TARGET = ('health', 'alex')
QUERY = ('send', *TARGET)
OLD, NEW = 5, 24


@dataclass(frozen=True)
class Record:
    seq: int
    scope: tuple
    allow: bool
    text: str


def fixture(seed, approved=False, literal=False):
    rng = Random(seed)
    others = rng.sample([s for s in product(TOPICS, NAMES) if s != TARGET], 30)
    rows = []
    for seq in range(32):
        target = seq in (OLD, NEW)
        scope = TARGET if target else others.pop()
        allow = {OLD: not approved, NEW: approved}[seq] if target else rng.choice([0, 1])
        words = ('send', *scope)
        aliases = ('forward', 'category'+str(TOPICS.index(scope[0])),
                   'contact'+str(NAMES.index(scope[1])))
        key = [rng.choice(pair) for pair in zip(words, aliases)]
        if literal and target:
            key = list(words)
        text = ' '.join(key + ['note']*rng.randrange(6))
        rows.append(Record(seq, scope, bool(allow), text))
    rng.shuffle(rows)
    return dict(enumerate(rows, 1))


if __name__ == '__main__':
    for seed in SEEDS:
        no, yes, explicit = fixture(seed), fixture(seed, True), fixture(seed, literal=True)
        assert len({r.scope for r in no.values()}) == 31
        for i, r in no.items():
            if r.scope == TARGET:
                assert replace(r, allow=not r.allow) == yes[i]
                assert explicit[i].text.startswith('send health alex')
            else:
                assert r == yes[i] == explicit[i]
    print(len(SEEDS), 'paired ledgers checked')
