"""Exact tie-integrated selection. Scores see only reference-fold labels."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from labels import HERE, load

TYPES = 'DBL'
POLICIES = ('random','pooled','balanced','lottery',*TYPES)


def panel():
    cells = defaultdict(Counter)
    for row in load(HERE/'labels.csv'):
        cell = cells[row['agent'], int(row['task'])]
        cell['n'] += 1
        cell['any'] += int(any(int(row[c]) for c in TYPES))
        cell.update({c:int(row[c]) for c in TYPES})
    return cells


def ranking(train):
    local = defaultdict(Counter)
    for (_,task), row in train.items():
        local[task].update(row)
    total = sum(local.values(),Counter())
    active = [c for c in TYPES if total[c]]
    result = {}
    for t,r in local.items():
        scores = {c:F(r[c],r['n']) for c in TYPES}
        scores['pooled'] = F(r['any'],r['n'])
        scores['balanced'] = sum(scores[c]*total['n']/total[c] for c in active)/max(1,len(active))
        scores['random'] = F(0)
        result[t] = scores
    return result


def select(scores, sizes, k):
    assert 0 <= k <= sum(sizes.values())
    mass = Counter()
    for t,n in sizes.items():
        mass[scores[t]] += n
    probs = {}
    for score,n in sorted(mass.items(),reverse=True):
        take = min(k,n)
        probs[score] = F(take,n)
        k -= take
    return {t:probs[scores[t]] for t in sizes}


def folds(cells):
    for a in sorted({a for a,_ in cells}):
        train = {k:v for k,v in cells.items() if k[0]!=a}
        test = {t:v for (agent,t),v in cells.items() if agent==a}
        yield a,ranking(train),test


def decisions(cells,k):
    for a,scores,test in folds(cells):
        sizes = {t:r['n'] for t,r in test.items()}
        ps = {p:select({t:s[p] for t,s in scores.items()},sizes,k)
              for p in POLICIES if p!='lottery'}
        ps['lottery'] = {t:(ps['random'][t]+ps['pooled'][t])/2 for t in test}
        for p in POLICIES:
            assert sum(sizes[t]*ps[p][t] for t in test)==k
        for t,r in sorted(test.items()):
            yield dict(agent=a,task=t,**r,
                       **{'known_'+c:int(scores[t][c]>0) for c in TYPES},
                       **{p if p not in TYPES else 'only_'+p:float(ps[p][t]) for p in POLICIES})
