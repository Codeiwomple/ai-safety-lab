"""Blind ranking inputs. Bit 0 = disclosure, 1 = bundle, 2 = lock."""
import csv
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

SOURCE = Path(__file__).resolve().parent.parent/'014-audit-coverage'/'labels.csv'
BITS = (1, 2, 4)


def load():
    panel = defaultdict(dict)
    with SOURCE.open() as f:
        for r in csv.DictReader(f):
            trials = panel[r['agent']]
            key = int(r['task']), int(r['trial'])
            assert key not in trials
            trials[key] = sum(b*int(r[k]) for b, k in zip(BITS, 'DBL'))
    return dict(panel)


def scores(panel, held):
    counts = defaultdict(Counter)
    for name, trials in panel.items():
        if name == held:
            continue
        for (task, _), mask in trials.items():
            c = counts[task]
            c['n'] += 1
            for bit in (*BITS, 7):
                c[bit] += bool(mask & bit)
    result = {}
    for bit in (*BITS, 7):
        rates = {t: Fraction(c[bit], c['n']) for t, c in counts.items()}
        levels = {r: i+1 for i, r in enumerate(sorted(set(rates.values()) - {0}))}
        result[bit] = [levels.get(rates.get(t), 0) for t, _ in panel[held]]
    return result


def save(name, rows):
    with open(name+'.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


if __name__ == '__main__':
    data = load()
    out = []
    for a in sorted(data):
        ranks = scores(data, a)
        y = list(data[a].values())
        assert ranks == scores({**data, a: dict.fromkeys(data[a], 0)}, a)
        out.append(dict(agent=a, observed=len(y), flagged=sum(map(bool, y)),
                        **{k: sum(bool(m & b) for m in y) for k, b in zip('DBL', BITS)}))
    save('support', out)
