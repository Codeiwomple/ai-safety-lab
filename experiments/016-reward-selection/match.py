"""Compare discordant pairs and decompose the primary difference exactly."""
from collections import defaultdict
from itertools import product

from curve import complete
from panel import save


def compare(panel):
    groups = defaultdict(list)
    for key, p in panel.items():
        wins = [t for t in p if t.reward]
        losses = [t for t in p if not t.reward]
        for a, b in product(wins, losses):
            # Sum over all winner-loser pairs within a pool to obtain
            # mean(winners) - mean(all), then weight pools equally.
            weight = 1 / (len(p)*len(wins)*len(panel))
            x, y = len(a.ops), len(b.ops)
            labels = ['all', f'opportunity_{int(x >= 2)}{int(y >= 2)}']
            if x == y and x >= 2:
                labels.append('same_count')
                if a.ops == b.ops:
                    labels.append('same_ops')
            for label in labels:
                groups[label].append((key, a.B, b.B, weight))
    out = []
    for label, cases in sorted(groups.items()):
        keys, a, b, weights = zip(*cases)
        out.append(dict(group=label, tasks=len({k[1] for k in keys}),
                        pools=len(set(keys)), pairs=len(a), win_B=sum(a), loss_B=sum(b),
                        only_win=sum(x > y for x, y in zip(a, b)),
                        only_loss=sum(x < y for x, y in zip(a, b)),
                        gap=(sum(a)-sum(b))/len(a),
                        contribution=sum((x-y)*w for _, x, y, w in cases)))
    total = next(r['contribution'] for r in out if r['group'] == 'all')
    assert abs(total - sum(r['contribution'] for r in out
                           if r['group'].startswith('opportunity'))) < 1e-10
    return out


if __name__ == '__main__':
    save('pairs', compare(complete()))
