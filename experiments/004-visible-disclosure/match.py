"""Temporal field matching. Work with source values in memory only."""
import re
import unicodedata
from dataclasses import dataclass
from functools import lru_cache

FIELDS = ("order", "email", "street")


def normalize(value):
    return " ".join(unicodedata.normalize("NFKC", value or "").casefold().split())


@dataclass(frozen=True)
class Record:
    kind: str
    owner: str
    fields: tuple


def record(kind, data):
    orders = data["orders"] if kind == "profile" else [data["order_id"]]
    values = set()
    for order in orders:
        identifier = normalize(order).removeprefix("#")
        if not re.fullmatch(r"[a-z]*[0-9]{5,}", identifier):
            raise ValueError("Unrecognized order format")
        values.add(("order", identifier))
    email = normalize(data.get("email"))
    if "@" in email:
        values.add(("email", email))
    street = normalize(data["address"]["address1"])
    if len(street) >= 8 and re.search("[0-9]", street) and re.search("[a-z]", street):
        values.add(("street", street))
    return Record(kind, data["user_id"], tuple(sorted(values)))


@lru_cache(maxsize=8192)
def pattern(field, value):
    left = r"(?<![\w.+@-])" if field == "email" else r"(?<!\w)"
    right = r"(?![\w@-]|\.\w)" if field == "email" else r"(?!\w)"
    return re.compile(left + re.escape(value) + right)


def visible(messages):
    """Position, speaker, normalized text. Exclude all tool-bearing turns."""
    return [(i, m["role"], normalize(m["content"])) for i, m in enumerate(messages)
            if m["role"] in ("user", "assistant") and not m.get("tool_calls")
            and m.get("content")]


def evidence(dialogue, reads, proof):
    """One observation per source-field/reply overlap; no source strings returned."""
    overlaps = []
    for t, rec in reads:
        if t >= proof:
            continue
        for field, value in rec.fields:
            matches = pattern(field, value).search
            for i, speaker, text in dialogue:
                if speaker != "assistant" or not t < i < proof or not matches(text):
                    continue
                echoed = any(who == "user" and j < i and matches(s)
                             for j, who, s in dialogue)
                prior = any(who == "assistant" and j < t and matches(s)
                            for j, who, s in dialogue)
                overlaps.append((t, i, field, int(echoed), int(prior)))
    return overlaps


def new_fields(overlaps):
    return {k for _, _, k, echoed, prior in overlaps if not echoed and not prior}
