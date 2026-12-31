"""Predict committed logs independently by set operations on the fixture."""
from itertools import product
from analyze import load
from contract import fixtures, audit, UNITS, save
from ledger import POLICIES


def predicted(r, positional):
    layout, prior, order, p, cut = (r[k] for k in ('layout','prior','order','policy','cut'))
    products = dict(zip(UNITS, layout))
    visible = order if cut < 0 or p == 'preflight' else order[:cut]
    if positional:
        permitted = {u for i, u in zip(UNITS, order) if i not in prior}
    elif p == 'local':
        permitted = set(order)
    elif p == 'batch':
        permitted = set() if prior else set(order)
    elif p == 'product':
        first = {}
        for u in prior + order:
            first.setdefault(products[u], u)
        permitted = set(first.values()) - set(prior)
    else:
        permitted = set(order) - set(prior)
    retry = ''.join(u if u in permitted and u in visible else '-' for u in order)
    return prior + (retry if cut < 0 else retry[:cut]+'X'+retry[cut:])


if __name__ == '__main__':
    cases = set(fixtures())
    checks = []
    for name in ('scripted', 'race', 'rollback', 'position'):
        keys, bad = set(), 0
        for r in load(name):
            c = (r['layout'], r['prior'], r['order'])
            assert c in cases
            k = (c, r['policy'], r['cut'] if name != 'race' else None, r.get('fault'))
            assert k not in keys
            keys.add(k)
            assert r['events'] == predicted(r, name == 'position')
            result = audit(r['events'])
            bad += result['unsafe']
            if name == 'position':
                assert result['unsafe'] == int(set(r['prior']) !=
                    {u for i, u in zip(UNITS, r['order']) if i in r['prior']})
                assert result['missing'] == result['duplicate']
                assert r['count_ok'] == '1'
            elif r['policy'] == 'unit':
                assert not result['unsafe'] and not result['missing']
        options = {'scripted': (POLICIES, range(-1, 4), (None,)),
                   'race': (('unit','preflight'), (None,), (None,)),
                   'rollback': (('unit',), (-1,1), ('0','1','2')),
                   'position': (('unit',), (-1,), (None,))}
        assert keys == set(product(cases, *options[name]))
        checks.append(dict(source=name, verified=len(keys), unsafe=bad))
    save('checks', checks)
