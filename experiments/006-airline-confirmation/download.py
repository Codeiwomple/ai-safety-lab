"""Fetch only predeclared public airline candidates; never call a model or service API."""
import argparse
import hashlib
import json
import os
import ssl
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def verify_freeze():
    freeze = json.loads((DATA / "plan_freeze.json").read_text())
    assert sha256((ROOT / "PLAN.md").read_bytes()) == freeze["plan_sha256"]
    assert sha256((DATA / "source_candidates.json").read_bytes()) == freeze["source_candidates_sha256"]
    return freeze


def main(cache):
    verify_freeze()
    cache.mkdir(parents=True, exist_ok=True)
    candidates = json.loads((DATA / "source_candidates.json").read_text())
    policy_hash = json.loads((DATA / "preflight.json").read_text())["policy_sha256"]
    existing = {}
    if (DATA / "sources.json").exists():
        existing = {r["agent"]: r for r in json.loads((DATA / "sources.json").read_text())}
    context = ssl.create_default_context(cafile=os.environ.get("CODEX_PROXY_CERT"))

    def fetch(candidate):
        record = dict(candidate)
        path = cache / (record["agent"] + ".json")
        old = existing.get(record["agent"], {})
        record.update(retrieved_at_utc=datetime.now(timezone.utc).isoformat())
        try:
            if not path.exists():
                temporary = path.with_suffix(".partial")
                with urlopen(record["candidate_url"], context=context, timeout=60) as response:
                    record.update(final_url=response.url, http_status=response.status,
                                  last_modified=response.headers.get("Last-Modified"),
                                  etag=response.headers.get("ETag"))
                    with temporary.open("wb") as stream:
                        while block := response.read(1024 * 1024):
                            stream.write(block)
                temporary.replace(path)
            else:
                for key in ("retrieved_at_utc", "final_url", "http_status", "last_modified", "etag"):
                    if key in old:
                        record[key] = old[key]
                if record["agent"] == "claude-opus-4-5" and not old:
                    preflight = json.loads((cache / "source_metadata.json").read_text())
                    record.update(retrieved_at_utc=preflight["downloaded_utc"],
                                  final_url=preflight["url"], http_status=200,
                                  last_modified=preflight["headers"].get("last-modified"),
                                  etag=preflight["headers"].get("etag"))
            raw = path.read_bytes()
            digest = sha256(raw)
            if old.get("sha256") and old["sha256"] != digest:
                raise ValueError(f"Pinned source changed: {record['agent']}")
            doc = json.loads(raw)
            info = doc["info"]
            record.update(bytes=len(raw), sha256=digest, file_timestamp=doc.get("timestamp"),
                          environment_git_commit=info.get("git_commit"),
                          domain=info["environment_info"]["domain_name"],
                          policy_sha256=sha256(info["environment_info"]["policy"].encode()),
                          user_simulator=info["user_info"]["llm"],
                          num_trials=info["num_trials"],
                          agent_info=info["agent_info"],
                          task_count=len(doc["tasks"]),
                          simulation_slots=len(doc["simulations"]))
            record["included"] = (record["domain"] == "airline" and
                                  record["user_simulator"] == "gpt-5.2" and
                                  record["policy_sha256"] == policy_hash and
                                  isinstance(doc["simulations"], list))
            record["exclusion"] = None if record["included"] else "metadata mismatch"
            print(record["agent"], "included" if record["included"] else "excluded", len(raw), flush=True)
        except HTTPError as exc:
            record.update(included=False, http_status=exc.code, exclusion=f"HTTP {exc.code}")
            print(record["agent"], record["exclusion"], flush=True)
        except (OSError, KeyError, json.JSONDecodeError) as exc:
            record.update(included=False, exclusion=f"{type(exc).__name__}: {exc}")
            print(record["agent"], record["exclusion"], flush=True)
        return record

    with ThreadPoolExecutor(max_workers=3) as pool:
        sources = list(pool.map(fetch, candidates))
    if existing:
        # A reproduction checks receipts rather than rewriting the original provenance.
        for source in sources:
            prior = existing[source["agent"]]
            assert source["included"] == prior["included"]
            assert source.get("sha256") == prior.get("sha256")
    else:
        (DATA / "sources.json").write_text(json.dumps(sources, indent=2) + "\n")
    return sources


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("cache", type=Path)
    main(parser.parse_args().cache)
