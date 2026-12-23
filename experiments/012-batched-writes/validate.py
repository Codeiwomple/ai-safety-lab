"""Second pass over raw logs with a separate classifier and receipt matcher."""
import json
import sys
from collections import Counter
from pathlib import Path

BASE = Path(__file__).resolve().parent


def main(cache):
    counts = Counter()
    names = set()
    paths = (BASE.parent/'003-retail-authorization/data/sha256.txt').read_text()
    for line in paths.splitlines():
        doc = json.loads((cache / line.split()[1]).read_bytes())
        for run in doc['simulations']:
            if not run['messages']:
                continue
            m = run['messages']
            sizes = []
            for i, msg in enumerate(m):
                if msg['role'] != 'assistant':
                    continue
                writes = [c for c in msg.get('tool_calls') or []
                          if c['name'].startswith(('modify_', 'return_', 'exchange_', 'cancel_'))]
                names.update(c['name'] for c in writes)
                sizes.append(len(writes))
                if len(writes)<2:
                    continue
                counts['bundles'] += 1
                errors = []
                for call in writes:
                    reply = next(r for r in m[i+1:] if r['role']=='tool' and r['id']==call['id'])
                    errors.append(reply['content'].strip().lower().startswith('error'))
                    assert errors[-1] == reply['error']
                counts['mixed'] += int(len(set(errors))>1)
                counts['errors'] += sum(errors)
                counts['writes'] += len(errors)
            if run['reward_info']['reward']==1 and sum(sizes)>0:
                counts['eligible'] += 1
                counts['violations'] += int(max(sizes)>1)
    s = json.loads((BASE/'summary.json').read_text())
    assert len(names)==7
    assert counts['eligible']==s['primary']['n']
    assert counts['violations']==s['primary']['hits']
    assert counts['bundles']==s['bundles']['n']
    assert counts['writes']==s['bundles']['writes']
    assert counts['mixed']==s['bundles']['status'].get('mixed',0)
    print(dict(counts))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
