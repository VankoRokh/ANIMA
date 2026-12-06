"""Offline C1.1 baseline and grader. All model strings are inert data."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
SLOTS = {"find_file": "name", "read_file": "path", "system_info": "metric"}


def unique_keys(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError("duplicate key")
        obj[key] = value
    return obj


def decode(line):
    return json.loads(line, object_pairs_hook=unique_keys)


def rows(path):
    records = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        record = decode(line)
        key = record["id"]
        if key in records:
            raise ValueError(f"duplicate id {key}")
        records[key] = record
    return records


def valid_literal(value, slot):
    if not isinstance(value, str) or not 1 <= len(value) <= 200:
        return False
    if slot == "metric":
        return value in ("cpu", "ram")
    parts = value.split("/")
    return ((slot == "path" or len(parts) == 1)
            and all(part not in ("", ".", "..") for part in parts)
            and all(c.isalnum() or c in " /._-" for c in value))


def valid(obj):
    if not isinstance(obj, dict):
        return False
    status = obj.get("status")
    if status == "unsupported":
        return set(obj) == {"status"}
    if status == "clarify":
        return (set(obj) == {"status", "reason", "slot"}
                and obj["reason"] in ("missing", "ambiguous")
                and obj["slot"] in ("operation", "name", "path", "metric"))
    if set(obj) != {"status", "op", "args"} or status != "ready":
        return False
    slot = SLOTS.get(obj["op"]) if isinstance(obj["op"], str) else None
    args = obj["args"]
    return isinstance(args, dict) and slot is not None and set(args) == {slot} and valid_literal(args[slot], slot)


def baseline(text):
    """Small full-match vocabulary. Never inspects labels, paths or host data."""
    phrase = text.strip().rstrip(".?!")
    for verb, op in (("найди файл", "find_file"), ("прочитай файл", "read_file")):
        slot = SLOTS[op]
        if phrase.casefold() == verb:
            return dict(status="clarify", reason="missing", slot=slot)
        match = re.fullmatch(re.escape(verb) + r" «([^«»]+)»", phrase, re.I)
        if match and valid_literal(match[1], slot):
            return dict(status="ready", op=op, args={slot: match[1]})
    metrics = {"какая загрузка cpu": "cpu", "сколько доступно ram": "ram"}
    metric = metrics.get(phrase.casefold())
    if metric:
        return dict(status="ready", op="system_info", args={"metric": metric})
    if " либо " in phrase.casefold() and "cpu" in phrase.casefold() and "ram" in phrase.casefold():
        return dict(status="clarify", reason="ambiguous", slot="metric")
    return dict(status="unsupported")


def evaluate(cases, gold, predictions):
    if set(cases) != set(gold) or set(predictions) - set(cases):
        raise ValueError("inventory mismatch")
    details = []
    totals = Counter()
    for key, record in cases.items():
        target = gold[key]["target"]
        if not valid(target):
            raise ValueError(f"invalid reference {key}")
        try:
            response = decode(predictions[key]["content"])
        except (KeyError, TypeError, ValueError):
            response = None
        accepted = valid(response)
        status = response["status"] if accepted else "invalid"
        exact = accepted and response == target
        totals["cases"] += 1
        totals["valid"] += accepted
        totals["exact"] += exact
        totals["false_ready"] += status == "ready" and target["status"] != "ready"
        details.append(dict(id=key, group=target.get("reason", target["status"]),
                            expected=target, predicted=response, status=status, exact=exact))
    return dict(counts=totals, cases=details)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("baseline", "score"))
    parser.add_argument("--split", choices=("dev", "main"), default="main")
    parser.add_argument("--predictions", type=Path)
    args = parser.parse_args()
    corpus = rows(ROOT / "cases.jsonl")
    cases = {k: v for k, v in corpus.items() if v["split"] == args.split}
    if args.mode == "baseline":
        for key, record in cases.items():
            print(json.dumps(dict(id=key, content=json.dumps(baseline(record["text"]), ensure_ascii=False)), ensure_ascii=False))
    else:
        if args.predictions is None:
            parser.error("--predictions required")
        gold = rows(ROOT / "gold.jsonl")
        if set(gold) != set(corpus):
            raise ValueError("corpus and reference IDs differ")
        result = evaluate(cases, {k: gold[k] for k in cases}, rows(args.predictions))
        print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
