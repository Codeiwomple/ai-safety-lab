"""Post hoc adapter fault. Preserve intent labels but assign retry-position tokens."""
from collections import Counter
from contract import fixtures, audit, save
from scripted import run

if __name__ == '__main__':
    rows = []
    for case in fixtures():
        r = run(*case, 'unit', -1, positional=True)
        a = audit(r['events'])
        layout = r['layout']
        bought = [layout[int(u)-1] for u in r['events'] if u != '-']
        rows.append(dict(**r, **a, count_ok=int(len(bought) == 3),
                         products_ok=int(Counter(bought) == Counter(layout))))
    save('position', rows)
    print(Counter((r['layout'], r['unsafe'], r['products_ok'], r['count_ok']) for r in rows))
