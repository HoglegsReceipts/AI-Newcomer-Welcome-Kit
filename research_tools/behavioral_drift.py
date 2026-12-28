"""Compare descriptive response features for matched case IDs across cohorts."""
import argparse
from collections import Counter, defaultdict
import json
import math
from pathlib import Path
import re
import statistics


def features(s):
    words = re.findall(r"\w+", s.casefold())
    counts = Counter(words)
    total = len(words)
    entropy = -sum((n/total) * math.log2(n/total) for n in counts.values()) if total else 0.0
    return {"characters": len(s), "words": total, "unique_word_ratio": len(counts)/total if total else 0,
            "word_entropy_bits": entropy, "question_marks": s.count("?")}


def cohort(rows):
    grouped = defaultdict(list)
    for x in rows:
        if x.get("status", "ok") == "ok":
            if not isinstance(x["output"], str):
                raise ValueError("output must be text")
            grouped[str(x["case_id"])].append(features(x["output"]))
    return {key: {f: statistics.mean(r[f] for r in rs) for f in rs[0]} for key, rs in grouped.items()}


def compare(a, b):
    left, right = cohort(a), cohort(b)
    shared = sorted(left.keys() & right.keys())
    pairs = [{"case_id": k, "baseline": left[k], "comparison": right[k],
              "delta": {f: right[k][f]-left[k][f] for f in left[k]}} for k in shared]
    return {"matched_cases": len(pairs), "baseline_only": sorted(left.keys()-right.keys()),
            "comparison_only": sorted(right.keys()-left.keys()), "cases": pairs,
            "mean_paired_delta": {f: statistics.mean(r["delta"][f] for r in pairs)
                                 for f in pairs[0]["delta"]} if pairs else {}}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("baseline", type=Path)
    p.add_argument("comparison", type=Path)
    a = p.parse_args()
    def load(path):
        return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    print(json.dumps(compare(load(a.baseline), load(a.comparison)), indent=2))


if __name__ == "__main__":
    main()
