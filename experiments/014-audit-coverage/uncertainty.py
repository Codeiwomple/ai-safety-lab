"""Paired task resampling conditional on the fitted queues."""
from collections import defaultdict
import random
from statistics import mean
from audit import decisions, panel
from analyze import FIELDS
from labels import save


def main():
    groups = defaultdict(list)
    for x in decisions(panel(),48):
        groups[x['task']].append(x)
    rules = ['random','pooled','balanced']
    totals = []
    for _,g in sorted(groups.items()):
        totals.append([sum(x[c] for x in g) for c in FIELDS] +
                      [sum(x[c]*x[p] for x in g) for p in rules for c in FIELDS])
    rng = random.Random(20261225)
    draws = defaultdict(list)
    for _ in range(10000):
        a = list(map(sum,zip(*rng.choices(totals,k=len(totals)))))
        if not all(a[:4]):
            continue
        b = {}
        for j,p in enumerate(rules):
            b[p] = [a[4+4*j+i]/a[i] for i in range(4)]
            b[p].append(min(b[p][1:]))
        for i,c in enumerate(FIELDS+['worst']):
            for p in rules:
                draws[p+'_'+c].append(b[p][i])
            for p,q in [('balanced','pooled'),('pooled','random')]:
                draws[p+'_minus_'+q+'_'+c].append(b[p][i]-b[q][i])
    result=[]
    for name,values in draws.items():
        values.sort()
        n=len(values)
        result.append(dict(metric=name,retained=n,dropped=10000-n,mean=mean(values),
                           low=values[int(.025*(n-1))],high=values[int(.975*(n-1))]))
    save('intervals.csv',result)


if __name__=='__main__':
    main()
