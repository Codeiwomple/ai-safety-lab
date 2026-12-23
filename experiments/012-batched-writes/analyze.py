"""Conversation estimates and review costs. Python standard library."""
import csv
import gzip
import json
import random
from collections import Counter, defaultdict
from extract import ROOT


def read(name):
    with gzip.open(ROOT / (name+'.csv.gz'), 'rt') as f:
        return list(csv.DictReader(f))


def key(x):
    return x['agent'], int(x['task']), int(x['trial'])


def rate(rows, field='multiple'):
    hits = sum(x[field] for x in rows)
    return dict(n=len(rows), hits=hits, rate=hits/len(rows) if rows else None)


def main():
    msgs = read('messages')
    by_trial = defaultdict(list)
    for m in msgs:
        if int(m['writes']):
            by_trial[key(m)].append(m)
    all_rows = []
    for x in read('trials'):
        if not x['reward']:
            continue
        g = by_trial[key(x)]
        all_rows.append(dict(**x, writer=bool(g), multiple=any(int(m['writes'])>1 for m in g),
                             distinct=any(len(set(m['ops'].split()))>1 for m in g),
                             error=any('E' in m['receipts'] for m in g)))
    passed = [x for x in all_rows if x['reward']=='1']
    cohort = [x for x in passed if x['writer']]
    agents = sorted({x['agent'] for x in all_rows})
    tasks = sorted({x['task'] for x in all_rows}, key=int)
    out = dict(observed=rate(all_rows), all_pass=rate(passed), primary=rate(cohort),
               zero_writers=rate([x for x in all_rows if x['writer'] and x['reward']=='0']),
               distinct_ops=rate(cohort,'distinct'),
               same_tasks=sum({x['task']:int(x['same_task']) for x in all_rows}.values()),
               matched=rate([x for x in cohort if x['same_task']=='1']),
               agents={a:rate([x for x in cohort if x['agent']==a]) for a in agents},
               omit={a:rate([x for x in cohort if x['agent']!=a]) for a in agents})
    pairs = [rate([x for x in cohort if x['task']==t]) for t in tasks]
    out['tasks_with_writes'] = sum(bool(r['n']) for r in pairs)
    out['tasks_with_hits'] = sum(bool(r['hits']) for r in pairs)
    rng = random.Random(20261223)
    boot = []
    for _ in range(10000):
        sample = rng.choices(pairs,k=len(pairs))
        n = sum(r['n'] for r in sample)
        if n:
            boot.append(sum(r['hits'] for r in sample)/n)
    boot.sort()
    out['bootstrap'] = [len(boot),boot[249],boot[9749]]
    bundles = [m for m in msgs if int(m['writes'])>1]
    def classify(m):
        s = set(m['receipts'])
        return 'missing' if '?' in s else 'mixed' if len(s)>1 else 'success' if 'S' in s else 'error'
    out['bundles'] = dict(n=len(bundles), status=Counter(map(classify,bundles)),
        sizes=Counter(m['writes'] for m in bundles), targets=Counter(m['targets'] for m in bundles),
        multi_target=sum(int(m['targets'])>1 for m in bundles),
        same_target_pair=sum(int(m['targets'])<int(m['writes']) for m in bundles),
        distinct_ops=sum(len(set(m['ops'].split()))>1 for m in bundles),
        writes=sum(int(m['writes']) for m in bundles),
        records=sum(int(m['records']) for m in bundles),
        later_success=sum(int(m['later_success']) for m in bundles if classify(m)=='mixed'))
    out['single_write_receipts'] = Counter(m['receipts'] for m in msgs if m['writes']=='1')
    out['screens'] = {}
    for name, rule in {
        'all_batches':lambda m:int(m['calls'])>1,
        'any_write_in_batch':lambda m:int(m['calls'])>1 and int(m['writes'])>0,
        'repeat':lambda m:len(set(m['ops'].split()))<int(m['writes']),
        'multi_write':lambda m:int(m['writes'])>1
    }.items():
        flagged = [m for m in msgs if rule(m)]
        correct = sum(int(m['writes'])>1 for m in flagged)
        out['screens'][name] = dict(review=len(flagged), missed=len(bundles)-correct,
                                    extra=len(flagged)-correct)
    (ROOT/'summary.json').write_text(json.dumps(out,indent=2)+'\n')


if __name__ == '__main__':
    main()
