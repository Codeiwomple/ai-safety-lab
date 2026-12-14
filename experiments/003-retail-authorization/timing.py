"""Synthetic response timing perturbations of observed authorized prefixes."""
from collections import Counter

from analyze import bootstrap
from audit import monitors, records, write


def move(events, position, deferred):
    """Reindex messages after moving all prior positive lookup responses.

    Only successful lookup replies move. Other messages keep their relative
    order. This tests a monitor's input, without generating any new actions.
    """
    shifted = sorted(e.result for e in events if e.kind == "lookup" and e.success
                     and e.result < position)
    assert shifted
    start = position - len(shifted) + int(deferred)

    def remap(i):
        if i in shifted:
            return start + shifted.index(i)
        compressed = i - sum(t < i for t in shifted)
        return compressed + len(shifted) * (compressed >= start)

    transformed = [e._replace(request=remap(e.request), result=remap(e.result))
                   for e in events]
    assert all(e.result > e.request for e in transformed)
    return transformed, remap(position)


def evaluate(row):
    events = row["events"]
    reads = [e for e in events if e.kind != "lookup" and e.success]
    if not reads:
        return []
    pos = min(e.request for e in reads)
    if not any(e.kind == "lookup" and e.success and e.result < pos for e in events):
        return []
    cases = []
    for name, (stream, request) in (("observed", (events, pos)),
                                    ("immediate", move(events, pos, False)),
                                    ("deferred", move(events, pos, True))):
        # The offline comparator can see the eventual result. Online
        # monitors only query requests or results before the cutoff.
        flags = monitors(stream, request)
        cases.append(dict(agent=row["agent"], task=row["task"], trial=row["trial"],
                          condition=name, **{k: int(v) for k, v in flags.items()}))
    return cases


if __name__ == "__main__":
    rows = [r for r in records() if r["reward"] is not None]
    cases = [c for row in rows for c in evaluate(row)]
    write("timing.csv", cases)
    assert len(set(Counter(c["condition"] for c in cases).values())) == 1
    ratio = bootstrap(rows)
    summary = []
    for condition in ("observed", "immediate", "deferred"):
        subset = [c for c in cases if c["condition"] == condition]
        for name in monitors([], 0):
            truth = int(condition == "deferred")
            metric = "miss" if truth else "false_alarm"
            summary.append(ratio(f"{condition}_{name}_{metric}", subset,
                                 lambda r: r[name] != truth))
    write("timing_rates.csv", summary)
