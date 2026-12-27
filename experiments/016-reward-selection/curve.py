"""Save exact policy expectations by pool and in aggregate."""
import csv
import gzip
import io

from panel import pools, save
from select_runs import average, expected


def complete():
    return {k: p for k, p in pools().items() if len(p) == 4}


if __name__ == '__main__':
    panel = complete()
    raw, means = [], []
    for n in range(1, 5):
        outcomes = []
        for (agent, task), p in panel.items():
            point = expected(p, n, 'reward')
            raw.append(dict(agent=agent, task=task, n=n, **point))
            outcomes.append(point)
        means.append(dict(n=n, pools=len(panel), **average(outcomes)))
    # A random singleton is the uniform baseline at every size.
    save('curve', means)
    data = io.StringIO()
    writer = csv.DictWriter(data, fieldnames=list(raw[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(raw)
    with gzip.GzipFile('by_pool.csv.gz', 'wb', mtime=0) as f:
        f.write(data.getvalue().encode())
