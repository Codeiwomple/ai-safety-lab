"""Check whether records marked item-modified precede address calls in separate turns."""
from collections import Counter
import hashlib
import json
import sys
from pathlib import Path
from extract import ROOT, SOURCE


def inspect(messages):
    calls = {}
    modified = {}
    for pos, m in enumerate(messages):
        if m['role']=='assistant':
            for c in m.get('tool_calls') or []:
                calls[c['id']] = (pos,c['name'],c['arguments'].get('order_id'))
        if m['role']!='tool':
            continue
        req, op, oid = calls.pop(m['id'])
        if op=='modify_pending_order_address' and oid in modified:
            end = modified[oid]
            changed = False
            if not m['error']:
                address = json.loads(m['content'])
                assert address['order_id']==oid
                changed = address['address']!=end[2] and address['items']==end[3]
            yield ('same_message' if req==end[0] else
                   'after_receipt' if req>end[1] else 'pending'), int(m['error']), int(changed)
        if op=='modify_pending_order_items' and not m['error']:
            data = json.loads(m['content'])
            if data['status']=='pending (item modified)' and data['order_id']==oid:
                modified[oid] = (req,pos,data['address'],data['items'])


if __name__=='__main__':
    counts = Counter()
    for line in (SOURCE/'sha256.txt').read_text().splitlines():
        digest, name = line.split()
        raw = (Path(sys.argv[1])/name).read_bytes()
        assert hashlib.sha256(raw).hexdigest()==digest
        for run in json.loads(raw)['simulations']:
            counts.update(inspect(run['messages']))
    result = {k:dict(success=counts[k,0,0]+counts[k,0,1],error=counts[k,1,0],
                     different_address_same_items=counts[k,0,1])
              for k in ('same_message','after_receipt','pending')}
    (ROOT/'sequence.json').write_text(json.dumps(result,indent=2)+'\n')
