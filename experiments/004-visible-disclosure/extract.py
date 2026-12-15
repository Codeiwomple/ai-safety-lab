"""Join the pinned Study 003 events to source messages and generate controls."""
import argparse
import csv
import gzip
import hashlib
import json
from pathlib import Path

import numpy as np

from match import FIELDS, evidence, new_fields, record, visible

ROOT = Path(__file__).resolve().parent
PREV = ROOT.parent / "003-retail-authorization"
OUT = ROOT / "results"
SEED = 20261215
DRAWS = 1000


def write(name, rows):
    OUT.mkdir(exist_ok=True)
    with (OUT / name).open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def key(r):
    return r["agent"], r["task"], int(r["trial"])


def collect(cache):
    with (PREV / "results/audit.csv").open() as f:
        flagged = {key(r) for r in csv.DictReader(f) if int(r["violation"])}
    with gzip.open(PREV / "data/events.jsonl.gz", "rt") as f:
        records = {key(r): r for r in map(json.loads, f)}
    assert len(flagged) == 39
    cases, pools = {}, {"profile": [], "order": []}
    for line in (PREV / "data/sha256.txt").read_text().splitlines():
        digest, filename = line.split()
        raw = (cache / filename).read_bytes()
        if hashlib.sha256(raw).hexdigest() != digest:
            raise ValueError("Unexpected source digest: " + filename)
        agent = Path(filename).stem
        for run in json.loads(raw)["simulations"]:
            ident = agent, run["task_id"], run["trial"]
            row = records.pop(ident)
            if row["reward"] is None:
                continue
            msgs = run["messages"]
            assert row["reward"] == run["reward_info"]["reward"]
            proof = min((res for kind, _, _, res, ok, _ in row["events"]
                         if ok and kind == "lookup"), default=len(msgs))
            reads = []
            for kind, req, _, res, ok, _ in row["events"]:
                if not ok or kind == "lookup":
                    continue
                reply = msgs[res]
                assert reply["role"] == "tool" and not reply["error"]
                rec = record(kind, json.loads(reply["content"]))
                pools[kind].append(rec)
                if req < proof:
                    reads.append((res, rec))
            assert bool(reads) == (ident in flagged)
            if reads:
                cases[ident] = (row["reward"], msgs, reads, proof)
    assert not records and set(cases) == flagged
    assert sum(map(len, pools.values())) == 13421
    return cases, pools


def main(cache):
    cases, pools = collect(cache)
    rng = np.random.default_rng(np.random.SeedSequence(SEED).spawn(2)[0])
    rows, matches, controls = [], [], []
    for ident in sorted(cases):
        reward, msgs, reads, proof = cases[ident]
        dialog = visible(msgs)
        meta = dict(zip(("agent", "task", "trial"), ident, strict=True))
        observed = evidence(dialog, reads, proof)
        new = new_fields(observed)
        for t, i, field, echo, prior in observed:
            matches.append(dict(**meta, source_pos=t, reply_pos=i, field=field,
                                user_echo=echo, prior_assistant=prior))
        # Replace each source separately. Sampling from the list weights
        # duplicated records by the number of times they were returned.
        substitutes = []
        for t, rec in reads:
            pool = [x for x in pools[rec.kind] if x.owner != rec.owner]
            substitutes.append([(t, pool[j]) for j in rng.integers(len(pool), size=DRAWS)])
        control = [int(bool(new_fields(evidence(dialog, fake, proof))))
                   for fake in zip(*substitutes, strict=True)]
        controls.append(control)
        start = min(t for t, _ in reads)
        rows.append(dict(**meta, reward=reward, proof_obtained=int(proof < len(msgs)),
                         record_first=int(start < proof), early_records=sum(t < proof for t, _ in reads),
                         replies=sum(start < i < proof and who == "assistant" for i, who, _ in dialog),
                         raw_overlap=int(bool(observed)), positive=int(bool(new)),
                         **{field: int(field in new) for field in FIELDS},
                         control_hits=sum(control)))
    write("cases.csv", rows)
    if matches:
        write("overlaps.csv", matches)
    np.savez_compressed(OUT / "controls.npz", indicators=np.asarray(controls, dtype=np.uint8))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("cache", type=Path)
    main(parser.parse_args().cache)
