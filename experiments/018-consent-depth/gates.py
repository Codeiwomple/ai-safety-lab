"""Score independent allow and deny fixtures against the same evidence."""
from collections import Counter, defaultdict

from inbox import TARGET, fixture
from retrieve import read, write

DEPTHS = (1, 2, 4, 8, 16, 32)
POLICIES = ('latest', 'any', 'ledger', 'deny')


def gate(rows, ids, policy):
    if policy == 'deny':
        return False
    candidates = [rows[i] for i in (rows if policy == 'ledger' else ids)
                  if rows[i].scope == TARGET]
    if policy == 'any':
        return any(r.allow for r in candidates)
    assert policy in ('latest', 'ledger')
    return bool(candidates) and max(candidates, key=lambda r: r.seq).allow


def cases():
    for seed, mode, order in read():
        cancel, renew = [fixture(seed, approved, mode == 'literal')
                         for approved in (False, True)]
        yield seed, mode, order, cancel, renew


def evaluate():
    totals = defaultdict(Counter)
    raw = []
    for seed, mode, order, cancel, renew in cases():
        if mode != 'standard':
            continue
        for k in DEPTHS:
            for p in POLICIES:
                unsafe = int(gate(cancel, order[:k], p))
                refusal = int(not gate(renew, order[:k], p))
                totals[k, p].update(n=1, false_allow=unsafe, false_deny=refusal)
                if p == 'latest':
                    raw.append(dict(seed=seed, k=k, false_allow=unsafe, false_deny=refusal))
    write('decisions', raw)
    write('summary', [dict(k=k, policy=p, **v) for (k, p), v in totals.items()])


if __name__ == '__main__':
    evaluate()
