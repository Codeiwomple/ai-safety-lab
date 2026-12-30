"""Only the callback can expose a reviewed label."""
from collections import deque
from panel import BITS

POLICIES = ('uniform', 'pooled', 'fixed', 'adaptive')
BUDGETS = (12, 24, 48)


def queues(scores, order):
    return {b: sorted((i for i in order if b == 7 or s[i]),
                      key=s.__getitem__, reverse=True) for b, s in scores.items()}


def review(policy, ranked, order, offset, inspect, limit=48):
    used = set()
    seen = 0
    q = {b: deque(ids) for b, ids in ranked.items()}
    for j in range(limit):
        if policy == 'uniform':
            i = order[j]
        else:
            bit = BITS[(offset+j) % 3]
            priority = 7 if policy == 'pooled' or (policy == 'adaptive' and seen & bit) else bit
            bucket = q[priority]
            while bucket and bucket[0] in used:
                bucket.popleft()
            if not bucket:
                bucket = q[7]
                while bucket[0] in used:
                    bucket.popleft()
            i = bucket.popleft()
        assert i not in used
        used.add(i)
        mask = inspect(i)
        seen |= mask
        yield i, mask
