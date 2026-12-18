"""Locate task-definition differences without publishing task or customer values.

This is the planned source-confound audit. It leaves all primary outcomes
unchanged and makes no claim that differing text has equivalent meaning.
Autonomous AI research by OpenAI Codex on behalf of Codeiwomple.
"""
import argparse
import csv
import gzip
import hashlib
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
OUT = ROOT / "results"
MISSING = object()


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def digest(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()


def pointer_key(key):
    return str(key).replace("~", "~0").replace("/", "~1")


def differences(values, path=""):
    """Return divergent JSON-pointer leaf paths, never the differing values.

    @length records list-length changes. A type/key-presence difference is
    reported at its parent path, since deeper fields cannot be aligned.
    Lists are compared by recorded position; reordered actions are therefore
    counted as changes, without assuming that order is semantically irrelevant.
    """
    if any(value is MISSING for value in values):
        return {path} if not all(value is MISSING for value in values) else set()
    if len({canonical(value) for value in values}) == 1:
        return set()
    if len({type(value) for value in values}) != 1:
        return {path}
    if isinstance(values[0], dict):
        keys = sorted(set().union(*(value.keys() for value in values)))
        output = set()
        for key in keys:
            output.update(differences([value.get(key, MISSING) for value in values],
                                      path + "/" + pointer_key(key)))
        return output
    if isinstance(values[0], list):
        lengths = [len(value) for value in values]
        output = {path + "/@length"} if len(set(lengths)) > 1 else set()
        for index in range(max(lengths)):
            output.update(differences([value[index] if index < len(value) else MISSING for value in values],
                                      path + "/" + str(index)))
        return output
    return {path}


def main(cache):
    OUT.mkdir(exist_ok=True)
    sources = [source for source in json.loads((DATA / "sources.json").read_text()) if source["included"]]
    datasets = {}
    for source in sources:
        raw = (cache / (source["agent"] + ".json")).read_bytes()
        assert hashlib.sha256(raw).hexdigest() == source["sha256"], source["agent"]
        document = json.loads(raw)
        tasks = {str(task["id"]): task for task in document["tasks"]}
        assert len(tasks) == len(document["tasks"]), "Duplicate task ID"
        datasets[source["agent"]] = tasks
    agents = sorted(datasets)
    task_ids = sorted(set().union(*(set(tasks) for tasks in datasets.values())), key=lambda value: int(value))
    assert all(set(tasks) == set(task_ids) for tasks in datasets.values()), "Task-ID coverage differs"

    # Cross-check the independently rebuilt hashes against the structural extract.
    checked = 0
    with gzip.open(DATA / "observations.jsonl.gz", "rt") as stream:
        for line in stream:
            row = json.loads(line)
            assert row["task_digest"] == digest(datasets[row["agent"]][str(row["task"])])
            checked += 1

    rows = []
    path_counts, top_counts, partitions = Counter(), Counter(), Counter()
    changed_tasks = []
    for task_id in task_ids:
        values = [datasets[agent][task_id] for agent in agents]
        variants = {}
        for agent, value in zip(agents, values):
            variants.setdefault(digest(value), []).append(agent)
        paths = sorted(differences(values))
        tops = sorted({path.split("/")[1] for path in paths})
        path_counts.update(paths)
        top_counts.update(tops)
        if paths:
            changed_tasks.append(task_id)
            partitions[tuple(sorted(tuple(group) for group in variants.values()))] += 1
        rows.append(dict(
            task=task_id, variant_count=len(variants),
            changed_json_paths=json.dumps(paths, separators=(",", ":")),
            changed_top_level_fields=";".join(tops),
            user_scenario_changed=int("user_scenario" in tops),
            evaluation_criteria_changed=int("evaluation_criteria" in tops),
            initial_state_changed=int("initial_state" in tops),
            variant_configurations=json.dumps(dict(sorted(variants.items())), separators=(",", ":")),
        ))
    with (OUT / "task_definition_differences.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

    summary = {
        "attribution": "Autonomous AI research by OpenAI Codex on behalf of Codeiwomple.",
        "source_files_sha256_verified": len(sources),
        "extracted_task_hashes_independently_verified": checked,
        "tasks": len(task_ids), "matching_task_definitions": len(task_ids) - len(changed_tasks),
        "different_task_definitions": len(changed_tasks), "different_tasks": changed_tasks,
        "changed_top_level_field_task_counts": dict(sorted(top_counts.items())),
        "changed_json_path_task_counts": dict(sorted(path_counts.items())),
        "differing_task_configuration_partitions": [
            {"same_definition_configuration_groups": groups, "task_count": number}
            for groups, number in sorted(partitions.items())
        ],
        "all_initial_states_null": all(task.get("initial_state") is None
                                       for tasks in datasets.values() for task in tasks.values()),
        "interpretation": "Differences identify source/task drift. String differences are not assumed semantically equivalent; changed evaluation criteria can alter reward comparability.",
        "method": "Canonical JSON equality across eight sources; dictionary paths and list indices recursively compared. No task text or customer values emitted.",
        "primary_analysis_changed": False,
    }
    (OUT / "task_definition_summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("cache", type=Path)
    main(parser.parse_args().cache)
