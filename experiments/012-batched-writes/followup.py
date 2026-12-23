"""Exploratory selection and same-order diagnostics. No target values exported."""
import sys
from collections import Counter, defaultdict
from itertools import product
from math import comb
from pathlib import Path
from analyze import read
from extract import ROOT, SOURCE, write
import json


def margins(keys):
    strata = defaultdict(Counter)
    for m in read('messages'):
        for op, flag in zip(m['ops'].split(),m['receipts'],strict=True):
            assert flag in 'SE'
            z = strata[tuple(dict(m,op=op)[k] for k in keys)]
            z['n'] += 1
            z['b'] += int(m['writes'])>1
            z['e'] += flag=='E'
    p, expected, overlap, shared_errors = 1.,0.,0,0
    for z in strata.values():
        n,b,e = z['n'],z['b'],z['e']
        expected += e*b/n
        p *= comb(n-b,e)/comb(n,e)
        if 0<b<n:
            overlap += b
            shared_errors += e
    return dict(expected=expected,p_zero=p,bundled_in_overlap=overlap,errors_in_overlap=shared_errors)


def pairs(run, agent):
    msgs = run['messages']
    prior = {}
    for pos,m in enumerate(msgs):
        if m['role']=='tool' and not m['error']:
            try:
                record = json.loads(m['content'])
            except ValueError:
                continue
            if isinstance(record,dict) and {'order_id','items','address'}<=record.keys():
                prior[record['order_id']] = record
        if m['role']!='assistant':
            continue
        calls = m.get('tool_calls') or []
        def find(suffix):
            return [c for c in calls if c['name']=='modify_pending_order_'+suffix]
        for a,b in product(find('address'),find('items')):
            target = a['arguments']['order_id']
            if b['arguments']['order_id']!=target:
                continue
            def result(c):
                p = next(i for i in range(pos+1,len(msgs))
                         if msgs[i]['role']=='tool' and msgs[i]['id']==c['id'])
                assert not msgs[p]['error']
                r = json.loads(msgs[p]['content'])
                assert r['order_id']==target
                return p,r
            i,addr = result(a)
            j,item = result(b)
            def matches(r):
                args = a['arguments']
                changed = b['arguments']
                ids = Counter(x['item_id'] for x in r['items'])
                requested = Counter(changed['new_item_ids'])
                return (int(all(r['address'].get(k)==v for k,v in args.items() if k!='order_id')),
                        int(not (requested-ids)))
            before = prior.get(target)
            old = matches(before) if before else (-1,-1)
            # Require the exact multiset substitution, including unchanged items.
            def exact(r):
                if not before:
                    return -1
                args = b['arguments']
                ids = lambda rec: Counter(x['item_id'] for x in rec['items'])
                wanted = ids(before)
                wanted.subtract(args['item_ids'])
                wanted.update(args['new_item_ids'])
                return int(wanted==ids(r) and wanted!=ids(before))
            yield dict(agent=agent,task=run['task_id'],trial=run['trial'],pos=pos,
                       reward=run['reward_info']['reward'],items_listed_first=int(calls.index(b)<calls.index(a)),
                       items_returned_first=int(j<i),prior_address=old[0],prior_items=old[1],
                       address_receipt_address=matches(addr)[0],address_receipt_items=matches(addr)[1],
                       items_receipt_address=matches(item)[0],items_receipt_items=matches(item)[1],
                       address_receipt_exact=exact(addr),items_receipt_exact=exact(item),
                       address_status=addr['status'],items_status=item['status'])


if __name__=='__main__':
    stats = {','.join(keys) or 'all':margins(keys) for keys in
             [[],['op'],['op','task'],['op','task','agent']]}
    (ROOT/'margins.json').write_text(json.dumps(stats,indent=2)+'\n')
    rows = []
    for line in (SOURCE/'sha256.txt').read_text().splitlines():
        _,name = line.split()
        doc = json.loads((Path(sys.argv[1])/name).read_bytes())
        for run in doc['simulations']:
            rows.extend(pairs(run,Path(name).stem))
    write('pairs.csv',rows)
