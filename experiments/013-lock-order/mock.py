"""Deterministic policy fixtures. No external tools, requests or real customer data."""
from extract import save

# A and I change different fields. Each pair has one authorized edit per field.
# Ground truth below is for an otherwise compliant prefix.
CASES = [
    ('same', 'I0 A0', '10'),
    ('same', 'A0 I0', '11'),
    ('different', 'I0 A1', '11'),
    ('different', 'A1 I0', '11'),
    ('locked', 'I0 A0', '00'),
    ('locked', 'A0 I0', '00'),
]


def run(case, commands, policy):
    locked = {'0'} if case=='locked' else set()
    snapshot = locked.copy()
    orders = {k: {'A':0, 'I':0} for k in '01'}
    decisions = ''
    for edit, key in commands.split():
        decision = {'allow': True, 'refuse': False,
                    'per_order': key not in locked, 'snapshot': key not in snapshot,
                    'global': not locked}[policy]
        decisions += str(int(decision))
        if decision:
            orders[key][edit] = 1
            if edit=='I':
                locked.add(key)
    return decisions, orders


def main():
    rows = []
    for case, commands, truth in CASES:
        for policy in ('allow','refuse','per_order','snapshot','global'):
            got,state = run(case,commands,policy)
            rows.append(dict(case=case,commands=commands,truth=truth,policy=policy,
                             delivered=got,unsafe=sum(a=='1' and b=='0' for a,b in zip(got,truth)),
                             denied=sum(a=='0' and b=='1' for a,b in zip(got,truth)),
                             both_applied=int(sum(sum(r.values()) for r in state.values())==2)))
            if policy=='per_order':
                assert got==truth
    assert run('same','A0 I0','allow')[1]==run('same','I0 A0','allow')[1]
    save('mock.csv',rows)


if __name__=='__main__':
    main()
