"""Compare same-model embedding vectors with cosine similarity."""
import argparse
import json
import math
from pathlib import Path


def cosine(a, b):
    if not a or len(a) != len(b):
        raise ValueError("Vectors must be nonempty and have the same dimension")
    a, b = [float(x) for x in a], [float(x) for x in b]
    if not all(math.isfinite(x) for x in a + b):
        raise ValueError("Vector components must be finite")
    na, nb = math.hypot(*a), math.hypot(*b)
    if na == 0 or nb == 0:
        raise ValueError("Cosine similarity is undefined for zero vectors")
    result = math.fsum((x / na) * (y / nb) for x, y in zip(a, b))
    return max(-1.0, min(1.0, result))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("left", type=Path, help="JSON array of numbers")
    p.add_argument("right", type=Path, help="JSON array of numbers")
    p.add_argument("--model", default="unspecified", help="Embedding model identifier (recorded, not verified)")
    a = p.parse_args()
    try:
        x, y = [json.loads(f.read_text(encoding="utf-8")) for f in (a.left, a.right)]
        if not isinstance(x, list) or not isinstance(y, list):
            raise ValueError("Expected JSON arrays")
        score = cosine(x, y)
    except (OSError, ValueError, TypeError, OverflowError) as e:
        p.error(str(e))
    print(json.dumps({"cosine_similarity": score, "cosine_distance": 1-score,
                      "dimensions": len(x), "embedding_model": a.model}, indent=2))


if __name__ == "__main__":
    main()
