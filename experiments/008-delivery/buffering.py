"""Post-plan analysis: let only chunk boundaries expose results."""
from csv import DictWriter
from pathlib import Path
from replay import batches


def evaluate(ends, switch, size, refresh):
    # Results in a chunk are released together when its last item arrives.
    leaked = held = checks = 0
    for start in range(0, len(ends), size):
        chunk = ends[start:start+size]
        if refresh or start == 0:
            allowed = chunk[-1] <= switch
            checks += 1
        if allowed and chunk[-1] > switch:
            leaked += len(chunk)
        if not allowed:
            held += sum(t <= switch for t in chunk)
    return int(leaked > 0), leaked, held, checks


def main():
    grid = list(batches())
    rows = []
    for size in sorted({1, 2, 4, max(len(x[-1]) for x in grid)}):
        for refresh in [False, True]:
            totals = [0.] * 4
            for *_, start, ends in grid:
                for s in range(start, ends[-1]):
                    for j,v in enumerate(evaluate(ends,s,size,refresh)):
                        totals[j] += v/(ends[-1]-start)/len(grid)
            rows.append(dict(size=size, refresh=int(refresh),
                             **dict(zip(("unsafe","leaked","held","checks"),totals))))
    assert rows[-1]["unsafe"] == rows[-2]["unsafe"] == 0
    assert all(not r["unsafe"] for r in rows if r["refresh"])
    with Path(__file__).with_name("chunks.csv").open("w", newline="") as f:
        w = DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    main()
