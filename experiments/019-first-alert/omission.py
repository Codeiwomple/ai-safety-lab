"""Vary evaluation mix only. Preserve reference scores and review outcomes."""
from collections import Counter
from analyze import estimates
from panel import load, save
from replay import REPS, read

if __name__ == '__main__':
    hits = Counter()
    alerts = Counter()
    for _, a, p, k, v in read(100):
        if k == 24:
            hits[a, p] += v[0]
            alerts[a, p] += sum(map(bool, v[1:]))
    rows = []
    for a in sorted(load()):
        _, contrasts = estimates(100, omit=a)
        row = dict(omitted=a)
        for p in ('pooled', 'fixed', 'adaptive'):
            row[p+'_hits_here'] = hits[a, p]/REPS
            row[p+'_alerts_here'] = alerts[a, p]/REPS
        for c in contrasts:
            if c['budget'] == 24:
                row[c['reference']+'_'+c['metric']+'_delta_without'] = c['delta']
        rows.append(row)
    save('omit', rows)
