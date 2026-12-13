"""Reduce public τ-bench results to numerical trial records. No trajectories.

Run with a directory containing the source files, or --download and an
empty directory to fetch the frozen set of submission IDs in sources.csv.
"""
import argparse
import csv
import gzip
import hashlib
import json
import math
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
BASE = "https://sierra-tau-bench-public.s3.us-west-2.amazonaws.com/submissions/"
INDEX = "https://taubench.com/visualizer-index.json"
INDEX_SHA = "cf627bb7a362a19b0b87ca4fbe8417e5a5cfbc88e85bfa7c3d05ec9651ff3de9"


def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True).encode()).hexdigest()


def candidates(index):
    if hashlib.sha256(index).hexdigest() != INDEX_SHA:
        raise ValueError("Index changed. Use the frozen manifest.")
    for item in json.loads(index)["entries"]:
        if (item["benchmark"] in ("core", "banking")
                and item["submissionType"] == "standard"
                and item["userSimulator"] == "gpt-5.2"):
            path = next(c["path"] for c in item["cells"] if c["domain"] == "banking_knowledge")
            assert path == item["id"] + "/trajectories/banking_knowledge"
            yield dict(submission=item["id"], org=item["org"], listed=item["date"])


def write(name, rows):
    with (DATA / name).open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def extract(folder, specs, download):
    sources, records, definitions = [], {}, {}
    for spec in sorted(specs, key=lambda x: x["submission"]):
        sub = spec["submission"]
        row = {k: spec[k] for k in ("submission", "org", "listed")}
        path = folder / sub
        if sub == "muse-spark-1-1_sierra_2026-08-04":
            # Both visualizer paths returned HTTP 404 on the collection date.
            sources.append(dict(row, timestamp="", seed="", sha256="", environment="",
                                user="", valid_trials="", role="unavailable"))
            continue
        if download and not path.exists():
            url = BASE + sub + "/trajectories/banking_knowledge/results.json"
            with urlopen(url, timeout=45) as response:
                path.write_bytes(response.read())
        raw = path.read_bytes()
        if raw.startswith(b"\x1f\x8b"):
            raw = gzip.decompress(raw)
        sha = hashlib.sha256(raw).hexdigest()
        if spec.get("sha256", sha) != sha:
            raise ValueError(f"Source changed for {sub}")
        obj = json.loads(raw)
        info = obj["info"]
        assert info["user_info"]["llm"] == "gpt-5.2"
        assert info["environment_info"]["domain_name"] == "banking_knowledge"
        definitions[sub] = {t["id"]: digest(t) for t in obj["tasks"]}
        sims = obj["simulation_index"]
        expected = {(t, i) for t in definitions[sub] for i in range(4)}
        valid = {(s["task_id"], s["trial"]): (int(s["reward"]), s["duration"])
                 for s in sims if s["reward"] in (0, 1) and s["duration"]
                 and math.isfinite(s["duration"]) and s["duration"] > 0}
        complete = len(sims) == len(expected) == 388 and valid.keys() == expected
        if complete:
            records[sub] = valid
        sources.append(dict(row, timestamp=obj["timestamp"], seed=info["seed"],
                            sha256=sha, environment=digest(info["environment_info"]),
                            user=digest(info["user_info"]), valid_trials=len(valid),
                            role="eligible" if complete else "incomplete"))

    earlier = {}
    for s in sorted(sources, key=lambda x: x["timestamp"]):
        if s["role"] == "eligible":
            if s["timestamp"][:10] <= "2026-05-06":
                earlier[s["org"]] = s["submission"]
                s["role"] = "superseded"
            else:
                s["role"] = "target"
    for s in sources:
        if s["submission"] in earlier.values():
            s["role"] = "reference"
    selected = [s["submission"] for s in sources if s["role"] in ("reference", "target")]
    assert len(earlier) == 4 and len(selected) == 12
    tasks = sorted(definitions[selected[0]])
    assert all(set(definitions[sub]) == set(tasks) for sub in selected)
    canonical = {t: int(len({definitions[sub][t] for sub in selected}) == 1) for t in tasks}
    rows = [dict(submission=sub, task=t, unchanged=canonical[t], trial=i, reward=y, seconds=d)
            for sub in selected for (t, i), (y, d) in sorted(records[sub].items())]
    write("sources.csv", sources)
    write("trials.csv", rows)
    print(len(rows), "runs,", sum(canonical.values()), "unchanged tasks")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    parser.add_argument("--download", action="store_true")
    parser.add_argument("--index", type=Path, help="original archived index, if available")
    args = parser.parse_args()
    args.folder.mkdir(parents=True, exist_ok=True)
    if args.index:
        panel = list(candidates(args.index.read_bytes()))
    else:
        with (DATA / "sources.csv").open() as f:
            panel = list(csv.DictReader(f))
    extract(args.folder, panel, args.download)
