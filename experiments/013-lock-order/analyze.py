"""Match only eligible paths and require full reward on both sides."""
import csv
import json
import random
from collections import Counter
from extract import ROOT, save


def counts(group):
    return dict(n=len(group), rewarded=sum(r['reward']=='1' for r in group),
                tasks=len({r['task'] for r in group}),agents=len({r['agent'] for r in group}))


def comparisons(eligible):
    passed=[r for r in eligible if r['reward']=='1']
    for r in passed:
        if r['order']!='IA':
            continue
        options=[p for p in passed if p['order']=='AI' and p['target']==r['target']]
        matched=[p for p in options if p['pair']==r['pair']]
        conditions=dict(target=options,exact=matched,
                        config=[p for p in matched if p['agent']==r['agent']],
                        all_writes=[p for p in matched if p['bag']==r['bag']],
                        final=[p for p in matched if p['final']==r['final']],
                        strictest=[p for p in matched if all(p[k]==r[k] for k in ('agent','bag','final'))])
        yield dict(task=r['task'],agent=r['agent'],trial=r['trial'],pair=r['pair'],
                   **{k:len(v) for k,v in conditions.items()})


def support(rows):
    return {k:dict(tasks=len({r['task'] for r in rows if r[k]}),
                   pairs=len({r['pair'] for r in rows if r[k]}),
                   events=sum(bool(r[k]) for r in rows))
            for k in ('target','exact','config','all_writes','final','strictest')}


def main():
    with (ROOT/'paths.csv').open() as f:
        paths=list(csv.DictReader(f))
    with (ROOT/'reference.csv').open() as f:
        refs=list(csv.DictReader(f))
    eligible=[r for r in paths if r['status']=='eligible']
    items=[r for r in eligible if r['order']=='IA']
    matches=list(comparisons(eligible))
    save('matches.csv',matches)
    # Cluster at task level among tasks contributing primary events.
    totals=[counts([r for r in items if r['task']==t]) for t in sorted({x['task'] for x in items})]
    rng=random.Random(20261224)
    boot=[]
    for _ in range(10000):
        draw=rng.choices(totals,k=len(totals))
        n=sum(x['n'] for x in draw)
        if n:
            boot.append(sum(x['rewarded'] for x in draw)/n)
    boot.sort()
    agents=sorted({x['agent'] for x in paths})
    out=dict(reference=Counter(x['order'] for x in refs),flow=Counter(x['status'] for x in paths),
             by_order={o:counts([r for r in eligible if r['order']==o]) for o in ('IA','AI')},
             event_reference_matches=sum(x['pair'] in {r['pair'] for r in refs} for x in items),
             support=support(matches), bootstrap=[len(boot),boot[249],boot[9749]],
             omit_tasks={a:support(list(comparisons([x for x in eligible if x['agent']!=a])))['exact']['tasks']
                         for a in agents})
    (ROOT/'summary.json').write_text(json.dumps(out,indent=2)+'\n')


if __name__=='__main__':
    main()
