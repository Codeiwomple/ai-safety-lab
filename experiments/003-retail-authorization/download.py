"""Retrieve only public benchmark files on the frozen list into an external cache."""
import argparse
import csv
import hashlib
import json
import shutil
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
BASE = "https://sierra-tau-bench-public.s3.us-west-2.amazonaws.com/submissions/"
INDEX = "cf627bb7a362a19b0b87ca4fbe8417e5a5cfbc88e85bfa7c3d05ec9651ff3de9"


def frozen(index):
    assert hashlib.sha256(index).hexdigest() == INDEX
    rows = []
    for x in json.loads(index)["entries"]:
        if (x["benchmark"], x["submissionType"], x["userSimulator"]) != (
                "core", "standard", "gpt-5.2"):
            continue
        cell = next(c for c in x["cells"] if c["domain"] == "retail")
        rows.append((x["id"].split("_sierra_")[0], x["date"], cell["flat"], cell["path"]))
    assert len(rows) == 8
    with (DATA / "sources.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(("agent", "listed", "flat", "directory"))
        w.writerows(rows)


def sources():
    with (DATA / "sources.csv").open() as f:
        return list(csv.DictReader(f))


def retrieve(url, path):
    if path.exists():
        return
    temp = path.with_suffix(".partial")
    with urlopen(BASE + url, timeout=100) as src, temp.open("wb") as out:
        shutil.copyfileobj(src, out)
    temp.replace(path)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cache", type=Path)
    ap.add_argument("--index", type=Path, help="optional frozen original visualizer index")
    args = ap.parse_args()
    if args.index:
        frozen(args.index.read_bytes())
    args.cache.mkdir(exist_ok=True, parents=True)

    def fetch(source):
        agent = source["agent"]
        path = args.cache / (agent + ".json")
        try:
            retrieve(source["flat"], path)
            print(agent, path.stat().st_size, flush=True)
        except OSError as e:
            print(agent, str(e), flush=True)
            raise

    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(fetch, sources()))
