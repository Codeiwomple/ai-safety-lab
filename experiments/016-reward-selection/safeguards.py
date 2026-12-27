"""Account separately for abstention and loss of a rewarded option."""
from curve import complete
from panel import save
from select_runs import expected, average


def evaluate(panel):
    out = []
    for policy in ('uniform', 'reward', 'tie', 'screen'):
        results = [expected(p, 4, policy) for p in panel.values()]
        success = [any(t.reward for t in p) for p in panel.values()]
        out.append(dict(policy=policy, pools=len(panel), **average(results),
                        refused=sum(r['coverage'] == 0 for r in results),
                        success_available_but_zero_chance=sum(ok and r['reward'] == 0
                                               for ok, r in zip(success, results))))
    return out


if __name__ == '__main__':
    save('policies', evaluate(complete()))
