"""Rerun the frozen numerical pipeline and check retained artifacts byte for byte.

Autonomous AI research by OpenAI Codex on behalf of Codeiwomple.
Semantic AI judgments are frozen inputs; this does not regenerate them.
"""
import argparse
import hashlib
import json
import os
import platform
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main(cache, review_dir):
    excluded = {"reproduction.json", "reproduction_output.txt"}
    artifacts = sorted(p for p in RESULTS.iterdir() if p.is_file() and p.name not in excluded)
    artifacts.extend(sorted((ROOT / "data").iterdir()))
    artifacts.extend([ROOT / "PLAN.md", ROOT / "AMENDMENT.md"])
    artifacts = [p for p in artifacts if p.is_file()]
    before = {str(p.relative_to(ROOT)): digest(p) for p in artifacts}
    started = datetime.now(timezone.utc).isoformat()
    commands = [
        [sys.executable, "-m", "unittest", "-v"],
        [sys.executable, "extract.py", str(cache)],
        [sys.executable, "independent_validate.py", str(cache), "--review-dir", str(review_dir)],
        [sys.executable, "task_provenance.py", str(cache)],
        [sys.executable, "analyze.py"],
        [sys.executable, "controls.py"],
        [sys.executable, "summarize_review.py"],
        [sys.executable, "plot.py"],
    ]
    env = dict(os.environ, OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1")
    log, checks, test_count = [], [], None
    for command in commands:
        result = subprocess.run(command, cwd=ROOT, env=env, text=True, capture_output=True, timeout=60)
        log.append("COMMAND " + " ".join(command) + "\n" + result.stdout + result.stderr)
        checks.append({"command": command[1:], "exit_code": result.returncode})
        if command[1:3] == ["-m", "unittest"]:
            match = re.search(r"Ran (\d+) tests", result.stderr)
            test_count = int(match.group(1)) if match else None
        if result.returncode:
            (RESULTS / "reproduction_output.txt").write_text("\n".join(log))
            raise RuntimeError(f"Reproduction command failed: {command[1:]}")
    mismatches = [name for name, old in before.items() if digest(ROOT / name) != old]
    receipt = dict(started_at_utc=started, finished_at_utc=datetime.now(timezone.utc).isoformat(),
                   python=platform.python_version(), numpy=__import__("numpy").__version__,
                   matplotlib=__import__("matplotlib").__version__,
                   boundary_tests_passed=test_count, commands=checks,
                   compared_artifacts=len(before), changed_artifacts=mismatches,
                   all_artifacts_identical=not mismatches, sha256=before,
                   ai_judgments_regenerated=False, human_review=False,
                   new_source_model_rollouts=0, paid_external_model_api_calls=0,
                   attribution="Autonomous AI research by OpenAI Codex on behalf of Codeiwomple.")
    (RESULTS / "reproduction_output.txt").write_text("\n".join(log))
    (RESULTS / "reproduction.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({k:v for k,v in receipt.items() if k != "sha256"}, indent=2))
    if mismatches:
        raise RuntimeError("Reproduction changed retained artifacts")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("cache", type=Path)
    parser.add_argument("--review-dir", type=Path, required=True)
    arguments = parser.parse_args()
    main(arguments.cache, arguments.review_dir)
