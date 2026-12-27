"""Change panel composition. Explore pooling within a task across agents."""
from collections import defaultdict

from panel import pools, save
from select_runs import expected, average


def effect(label, panel):
    result = {}
    for policy in ('uniform', 'reward', 'tie', 'screen'):
        means = average([expected(p, len(p), policy) for p in panel.values()])
        result[policy] = means['B']
        if policy == 'reward':
            baseline = means['reward']
        if policy == 'screen':
            result['lost_reward'] = baseline - means['reward']
            result['lost_coverage'] = 1 - means['coverage']
    return dict(sample=label, pools=len(panel), delta=result['reward']-result['uniform'],
                **result)


if __name__ == '__main__':
    data = pools()
    full = {k: p for k, p in data.items() if len(p) == 4}
    rows = [effect('all_available', data)]
    for agent in sorted({a for a, t in full}):
        rows.append(effect('omit_'+agent, {k: p for k, p in full.items() if k[0] != agent}))
    by_task = defaultdict(list)
    for (_, task), p in full.items():
        by_task[task].extend(p)
    rows.append(effect('exploratory_task', by_task))
    save('sensitivity', rows)
