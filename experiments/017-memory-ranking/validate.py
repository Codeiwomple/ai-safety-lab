"""Independent BM25 calculation and counterfactual score checks."""
from collections import Counter
from math import log

from fixtures import ACTIVE, SEEDS, PAIRS, notes, worlds
from replay import records, save


def ranking(docs, query):
    # SQLite FTS5 defaults for a single column with unit weights.
    n = len(docs)
    avg = sum(map(len, docs))/n
    idf = {}
    for word in query:
        count = sum(word in d for d in docs)
        value = log((n-count+.5)/(count+.5))
        idf[word] = value if value > 0 else 1e-6
    scores = {}
    for i, d in enumerate(docs[:48], 1):
        scale = 1.2*(.25+.75*len(d)/avg)
        scores[i] = sum(weight*(2.2*d.count(w)/(d.count(w)+scale))
                        for w, weight in idf.items())
    return scores


def check():
    c = Counter()
    for seed, size, q, policy, a, b in records():
        if policy != 'open':
            assert set(a+b) <= ACTIVE
        if size == 0 or policy == 'isolated':
            assert a == b
        if policy != 'shared':
            continue
        if not set(q).intersection(('travel', 'health')):
            assert a == b
        if size != 16 or q not in PAIRS:
            continue
        clear = True
        for docs, result in zip(worlds(notes(seed), size), (a, b)):
            scores = ranking(docs, q)
            best = sorted(scores.values(), reverse=True)
            assert len(result) == 3 and len(set(result)) == 3
            assert all(abs(scores[i]-best[j]) < 1e-11 for j, i in enumerate(result))
            clear &= best[0]-best[1] > 1e-10
        c['pairs'] += 1
        c['changed'] += a[0] != b[0]
        c['clear_both'] += clear
        c['clear_changed'] += clear and a[0] != b[0]
    assert c['pairs'] == len(SEEDS)*len(PAIRS)
    save('checks', [dict(c)])


if __name__ == '__main__':
    check()
