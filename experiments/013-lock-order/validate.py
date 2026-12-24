"""Rebuild candidate pairs without the primary parser, labels or outcome functions."""
import csv
import json
import hashlib
from collections import Counter
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
SOURCES = HERE.parent/'003-retail-authorization/data/sha256.txt'


def candidates(run, agent):
    ms = run['messages']
    calls = [(k,c) for k,m in enumerate(ms) if m['role']=='assistant'
             for c in m.get('tool_calls') or [] if c['name'].startswith(
                 ('cancel_', 'modify_', 'exchange_', 'return_'))]
    def reply(k,c):
        j=next(i for i in range(k+1,len(ms)) if ms[i]['role']=='tool' and ms[i]['id']==c['id'])
        return j,None if ms[j]['error'] else json.loads(ms[j]['content'])
    for k,c in calls:
        if c['name']!='modify_pending_order_items':
            continue
        oid=c['arguments']['order_id']
        others=[(p,z) for p,z in calls if z is not c and z['arguments'].get('order_id')==oid]
        if len(others)!=1 or others[0][1]['name']!='modify_pending_order_address':
            continue
        p,z=others[0]
        j,item=reply(k,c)
        q,addr=reply(p,z)
        if not (item and addr and (j<p or q<k)):
            continue
        assert item['order_id']==addr['order_id']==oid
        if j<p:
            if item['status']!='pending (item modified)' or item['address']==addr['address'] or item['items']!=addr['items']:
                continue
        elif any(item['address'].get(field)!=value for field,value in z['arguments'].items() if field!='order_id'):
            continue
        info=run['reward_info']
        yield dict(task=int(run['task_id']),trial=run['trial'],agent=agent,first=j<p,
                   args=(c['arguments'],z['arguments']),final=addr if j<p else item,
                   db=info['db_check']['db_match'],reward=info['reward'],
                   flags=[a['action_match'] for a in info['action_checks']],
                   bag=Counter(json.dumps([w['name'],w['arguments']],sort_keys=True) for _,w in calls))


def main(cache):
    pool=[]
    for line in SOURCES.read_text().splitlines():
        digest,name=line.split()
        raw=(cache/name).read_bytes()
        assert hashlib.sha256(raw).hexdigest()==digest
        for run in json.loads(raw)['simulations']:
            pool.extend(candidates(run,Path(name).stem))
    events=[x for x in pool if x['first']]
    with (HERE/'paths.csv').open() as f:
        expected={(x['agent'],int(x['task']),int(x['trial'])) for x in csv.DictReader(f)
                  if x['status']=='eligible' and x['order']=='IA'}
    assert len(events)==len(expected)
    assert {(x['agent'],x['task'],x['trial']) for x in events}==expected
    rows=[]
    for x in events:
        matches=[y for y in pool if not y['first'] and y['reward']==1 and
                 y['task']==x['task'] and y['args']==x['args']]
        full=[y for y in matches if y['final']==x['final'] and y['bag']==x['bag']]
        rows.append(dict(agent=x['agent'],task=x['task'],trial=x['trial'],reward=x['reward'],
                         database_match=int(x['db']),checks=len(x['flags']),
                         matched_checks=sum(x['flags']),reverse=len(matches),
                         same_record_and_writes=len(full),
                         plus_same_agent=sum(y['agent']==x['agent'] for y in full)))
    with (HERE/'validation.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


if __name__=='__main__':
    main(Path(sys.argv[1]))
