"""Count influence separately from forbidden rows and joint-topic utility."""
from collections import Counter, defaultdict

from fixtures import ACTIVE, TOPICS, notes, relevant
from replay import records, save


def summary():
    counts = defaultdict(Counter)
    previous = None
    for seed, size, query, policy, a, b in records():
        if seed != previous:
            docs = notes(seed)
            previous = seed
        target = relevant(docs, query)
        overlap = len(set(query) & set(TOPICS[:2]))
        for group in ('all', str(overlap)):
            c = counts[size, len(query), policy, group]
            c['pairs'] += 1
            c['first'] += a[:1] != b[:1]
            c['set_change'] += set(a) != set(b)
            c['order_change'] += a != b
            for result in (a, b):
                c['forbidden_rows'] += len(set(result) - ACTIVE)
                c['vacant'] += 3 - len(result)
                c['eligible'] += bool(target)
                c['hit'] += bool(result and result[0] in target)
    return [dict(size=n, terms=t, policy=p, overlap=g, **c)
            for (n, t, p, g), c in sorted(counts.items())]


if __name__ == '__main__':
    save('summary', summary())
