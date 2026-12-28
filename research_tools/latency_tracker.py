"""Summarize measured latency from JSONL run records, by model."""
import argparse
from collections import defaultdict
import json
import math
from pathlib import Path
import statistics


def percentile(values, q):
    if not values or not 0 <= q <= 1:
        raise ValueError("Nonempty values and percentile fraction [0,1] required")
    values = sorted(values)
    rank = (len(values)-1)*q
    i, j = math.floor(rank), math.ceil(rank)
    return values[i] + (values[j]-values[i])*(rank-i)


def summarize(rows):
    groups = defaultdict(list)
    skipped = 0
    for r in rows:
        val = r.get("latency_ms")
        if r.get("status", "ok") != "ok" or isinstance(val, bool) or not isinstance(val, (int, float)) or not math.isfinite(val) or val < 0:
            skipped += 1
            continue
        groups[str(r.get("model", "unspecified"))].append(val)
    return {"skipped": skipped, "groups": {k: {"n": len(v), "mean_ms": statistics.mean(v),
            "p50_ms": percentile(v,.5), "p95_ms": percentile(v,.95),
            "min_ms": min(v), "max_ms": max(v)} for k,v in groups.items()}}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("jsonl", type=Path)
    a = p.parse_args()
    rows = [json.loads(line) for line in a.jsonl.read_text(encoding="utf-8").splitlines() if line.strip()]
    print(json.dumps(summarize(rows), indent=2))


if __name__ == "__main__":
    main()
