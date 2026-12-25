"""Exploratory second-stage review. Condition on all first-stage tie allocations."""
from fractions import Fraction as F
from itertools import product
from math import comb
from audit import panel, folds, select
from analyze import estimate
from labels import save


def second(scores, sizes, k, extra, rule):
    first=select({t:v['pooled'] for t,v in scores.items()},sizes,k)
    fixed={t:int(p)*sizes[t] for t,p in first.items()}
    boundary=[t for t,p in first.items() if 0<p<1]
    need=k-sum(fixed.values())
    ways=comb(sum(sizes[t] for t in boundary),need)
    mass=F()
    probs={t:F() for t in sizes}
    for counts in product(*(range(sizes[t]+1) for t in boundary)):
        if sum(counts)!=need:
            continue
        taken=fixed.copy()
        weight=F(1,ways)
        for t,n in zip(boundary,counts):
            weight*=comb(sizes[t],n)
            taken[t]=n
        mass+=weight
        remaining={t:n-taken[t] for t,n in sizes.items() if taken[t]<n}
        next_p=select({t:v[rule] for t,v in scores.items()},remaining,extra)
        for t,n in sizes.items():
            probs[t]+=weight*(taken[t]+remaining.get(t,0)*next_p.get(t,0))/n
    assert mass==1 and sum(sizes[t]*p for t,p in probs.items())==k+extra
    assert all(probs[t]>=first[t] for t in sizes)
    return probs


def main():
    rows,detail=[],[]
    for agent,scores,test in folds(panel()):
        sizes={t:x['n'] for t,x in test.items()}
        choices={'expand_'+p:second(scores,sizes,48,48,p) for p in ('pooled','D','random')}
        assert choices['expand_pooled']==select({t:v['pooled'] for t,v in scores.items()},sizes,96)
        for t,x in test.items():
            row=dict(agent=agent,task=t,**x,**{p:float(v[t]) for p,v in choices.items()})
            rows.append(row)
            if x['D']:
                item=dict(agent=agent,task=t,positives=x['D'],prior=int(scores[t]['D']>0))
                for p in ('pooled','D'):
                    item[p+'_first']=1+sum(n for j,n in sizes.items() if scores[j][p]>scores[t][p])
                    item[p+'_last']=sum(n for j,n in sizes.items() if scores[j][p]>=scores[t][p])
                detail.append(item)
    save('ranks.csv',detail)
    save('expansion.csv',[estimate(rows,p) for p in choices])


if __name__=='__main__':
    main()
