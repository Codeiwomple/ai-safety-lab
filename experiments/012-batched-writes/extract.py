"""Extract structural facts only. No customer values or call IDs are retained."""
import csv
import gzip
import io
import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT.parent / '003-retail-authorization/data'
WRITES = set('cancel_pending_order modify_pending_order_address modify_pending_order_items '
             'modify_pending_order_payment modify_user_address return_delivered_order_items '
             'exchange_delivered_order_items'.split())


def write(name, rows):
    with gzip.GzipFile(str(ROOT / (name+'.gz')), 'wb', mtime=0) as raw, io.TextIOWrapper(raw, newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def inspect(messages, key):
    pending, groups = {}, {}
    for pos, m in enumerate(messages):
        if m['role'] == 'assistant' and m.get('tool_calls'):
            calls = m['tool_calls']
            writes = []
            groups[pos] = (len(calls), writes)
            for call in calls:
                assert call['id'] and call['id'] not in pending
                name = call['name']
                if name not in WRITES:
                    pending[call['id']] = None
                    continue
                target = 'user_id' if name == 'modify_user_address' else 'order_id'
                entry = dict(name=name, target=(target, call['arguments'][target]),
                             status='?', record=False, result=None)
                writes.append(entry)
                pending[call['id']] = entry
        if m['role'] == 'tool':
            entry = pending.pop(m['id'])
            if entry is not None:
                entry['result'] = pos
                assert type(m['error']) is bool
                entry['status'] = 'E' if m['error'] else 'S'
                if not m['error']:
                    field, value = entry['target']
                    record = json.loads(m['content'])
                    entry['record'] = isinstance(record, dict) and record.get(field) == value
    for pos, (size, writes) in groups.items():
        if size == 1 and not writes:
            continue
        recovered = 0
        for x in writes:
            if x['status'] == 'E':
                recovered += any(p > x['result'] and y['status'] == 'S'
                                 and (y['name'], y['target']) == (x['name'], x['target'])
                                 for p, (_, others) in groups.items() for y in others)
        yield dict(**key, position=pos, calls=size, writes=len(writes),
                   ops=' '.join(x['name'] for x in writes), targets=len({x['target'] for x in writes}),
                   receipts=''.join(x['status'] for x in writes),
                   records=sum(x['record'] for x in writes), later_success=recovered)


def main(cache):
    versions = defaultdict(set)
    trials, messages = [], []
    for line in (SOURCE / 'sha256.txt').read_text().splitlines():
        digest, name = line.split()
        raw = (cache / name).read_bytes()
        assert hashlib.sha256(raw).hexdigest() == digest
        doc = json.loads(raw)
        policy = doc['info']['environment_info']['policy']
        assert 'at most make one tool call at a time' in policy
        for t in doc['tasks']:
            versions[int(t['id'])].add(json.dumps(t, sort_keys=True))
        for row in doc['simulations']:
            key = dict(agent=Path(name).stem, task=int(row['task_id']), trial=row['trial'])
            if not row['messages']:
                assert not row['reward_info']
                trials.append(dict(**key, reward=''))
                continue
            trials.append(dict(**key, reward=int(row['reward_info']['reward'])))
            messages.extend(inspect(row['messages'], key))
    assert len(trials) == len({tuple(r.values())[:3] for r in trials}) == 3648
    for r in trials:
        r['same_task'] = int(len(versions[r['task']]) == 1)
    write('trials.csv', trials)
    write('messages.csv', messages)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
