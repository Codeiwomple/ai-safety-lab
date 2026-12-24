"""Derive content-free equality labels from the frozen retail submissions."""
from collections import Counter, defaultdict
import csv
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT.parent / "003-retail-authorization/data"
A, I = ("modify_pending_order_" + s for s in ("address", "items"))
WRITES = {A, I, "modify_pending_order_payment", "modify_user_address",
          "return_delivered_order_items", "exchange_delivered_order_items",
          "cancel_pending_order"}


def canon(x):
    return json.dumps(x, sort_keys=True, separators=(",", ":"))


def save(path, rows):
    with (ROOT / path).open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def writes(messages):
    pending, actions = {}, []
    for pos, m in enumerate(messages):
        if m["role"] == "assistant":
            for c in m.get("tool_calls") or []:
                if c["name"] in WRITES:
                    x = dict(name=c["name"], args=c["arguments"], start=pos,
                             end=None, record=None)
                    actions.append(x)
                    assert c["id"] not in pending
                    pending[c["id"]] = x
        elif m["role"] == "tool" and m["id"] in pending:
            x = pending.pop(m["id"])
            x["end"] = pos
            if not m["error"] and x["name"] in (A, I):
                x["record"] = json.loads(m["content"])
                assert x["record"]["order_id"] == x["args"]["order_id"]
    return actions


def pairs(actions):
    groups = defaultdict(list)
    for x in actions:
        if "order_id" in x["args"]:
            groups[x["args"]["order_id"]].append(x)
    for target, g in groups.items():
        a, i = ([x for x in g if x["name"] == name] for name in (A, I))
        if a and i:
            yield target, a, i, len(g)-len(a)-len(i)


def main(cache):
    registry = defaultdict(dict)

    def label(category, value):
        table = registry[category]
        return table.setdefault(canon(value), len(table)+1)

    refs, obs, bases, reference = [], [], Counter(), None
    slots = seen = 0
    for line in (SOURCE / "sha256.txt").read_text().splitlines():
        digest, name = line.split()
        raw = (cache/name).read_bytes()
        assert hashlib.sha256(raw).hexdigest() == digest
        doc = json.loads(raw)
        assert "will not be able to modify or cancel the order anymore" in doc["info"]["environment_info"]["policy"]
        tasks = {int(t["id"]): t["evaluation_criteria"] for t in doc["tasks"]}
        if reference is None:
            reference = tasks
            for t, criteria in sorted(tasks.items()):
                acts = [dict(name=c["name"], args=c["arguments"], start=j,
                             compare=c.get("compare_args")) for j,c in enumerate(criteria["actions"] or [])
                        if c["name"] in WRITES]
                for oid, a, i, other in pairs(acts):
                    unique = len(a)==len(i)==1
                    refs.append(dict(task=t,target=label("target",[t,oid]),
                        pair=label("pair",[t,a[0]["args"],i[0]["args"]]) if unique else "",
                        order=("IA" if i[0]["start"]<a[0]["start"] else "AI") if unique else "repeat",
                        other=other, compare_args=int(any(x["compare"] is not None for x in a+i)),
                        basis="+".join(criteria["reward_basis"])))
        assert reference == tasks
        for run in doc["simulations"]:
            slots += 1
            if not run["messages"]:
                continue
            seen += 1
            t = int(run["task_id"])
            info = run["reward_info"]
            bases["+".join(info["reward_basis"])] += 1
            acts = writes(run["messages"])
            bag = sorted(canon([x["name"], x["args"]]) for x in acts)
            for oid, aa, ii, other in pairs(acts):
                row = dict(agent=Path(name).stem, task=t, trial=run["trial"],
                           reward=int(info["reward"]), target=label("target",[t,oid]),
                           pair="", bag=label("bag",[t,bag]), final="", order="",
                           other=other, status="", lock="", changed="", preserved="",
                           address_match="", a_pos="", i_pos="", a_end="", i_end="")
                obs.append(row)
                if len(aa)!=1 or len(ii)!=1:
                    row["status"]="repeat"
                    continue
                a,i=aa[0],ii[0]
                row.update(pair=label("pair",[t,a["args"],i["args"]]),
                           a_pos=a["start"], i_pos=i["start"], a_end=a["end"], i_end=i["end"])
                if not a["record"] or not i["record"]:
                    row["status"]="missing_or_failed"
                    continue
                ar,ir=a["record"],i["record"]
                order=("batch" if a["start"]==i["start"] else "IA" if i["end"]<a["start"]
                       else "AI" if a["end"]<i["start"] else "overlap")
                last=ar if a["end"]>i["end"] else ir
                row.update(order=order, lock=int(ir["status"]=="pending (item modified)"),
                           changed=int(ar["address"]!=ir["address"]),
                           preserved=int(ar["items"]==ir["items"]),
                           address_match=int(all(ir["address"].get(k)==v for k,v in
                                                 a["args"].items() if k!="order_id")),
                           final=label("final",[t,oid,last["address"],
                                               sorted(x["item_id"] for x in last["items"])]))
                if other:
                    row["status"]="other_write"
                elif order in ("batch","overlap"):
                    row["status"]=order
                elif (order=="IA" and row["lock"] and row["changed"] and row["preserved"]) or (
                      order=="AI" and row["address_match"]):
                    row["status"]="eligible"
                else:
                    row["status"]="unconfirmed"
    save("reference.csv",refs)
    save("paths.csv",obs)
    print(slots,seen,bases,len(reference),len(refs),len(obs))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
