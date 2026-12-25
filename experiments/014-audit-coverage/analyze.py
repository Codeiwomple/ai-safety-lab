"""Pool expected counts across fixed-budget test folds."""
from audit import panel, decisions, POLICIES, TYPES
from labels import save
from math import fsum

FIELDS = ['any',*TYPES]


def column(p):
    return 'only_'+p if p in TYPES else p


def estimate(rows,p):
    prop = column(p)
    hits = {c:fsum(r[prop]*r[c] for r in rows) for c in FIELDS}
    totals = {c:sum(r[c] for r in rows) for c in FIELDS}
    recall = {c:hits[c]/totals[c] if totals[c] else None for c in FIELDS}
    reviews = fsum(r[prop]*r['n'] for r in rows)
    worst = min(recall[c] for c in TYPES) if all(totals[c] for c in TYPES) else None
    return dict(policy=p,reviews=reviews,negative=reviews-hits['any'],worst=worst,
                **recall,**{'miss_'+c:totals[c]-hits[c] for c in FIELDS})


def main():
    cells = panel()
    rates, omit, support = [],[],[]
    for k in [24,48,96]:
        rows=list(decisions(cells,k))
        for p in POLICIES:
            rates.append(dict(k=k,**estimate(rows,p)))
        if k!=48:
            continue
        save('inclusion.csv',rows)
        for a in sorted({r['agent'] for r in rows}):
            held=[r for r in rows if r['agent']==a]
            support.append(dict(agent=a,n=sum(r['n'] for r in held),
               **{c:sum(r[c] for r in held) for c in FIELDS},
               **{'unseen_'+c:sum(r[c] for r in held if not r['known_'+c]) for c in TYPES}))
            for p in POLICIES[:3]:
                omit.append(dict(omitted=a,**estimate([r for r in rows if r['agent']!=a],p)))
    save('estimates.csv',rates)
    save('omit.csv',omit)
    save('support.csv',support)


if __name__=='__main__':
    main()
