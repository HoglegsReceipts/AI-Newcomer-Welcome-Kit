"""Transparent English lexical tone indicators; not a trained classifier."""
import argparse
import json
from pathlib import Path
import re

LEXICONS = {
    "tentative": ("maybe", "perhaps", "possibly", "might", "uncertain", "likely"),
    "directive": ("must", "required", "ensure", "avoid", "do not", "please"),
    "positive": ("great", "excellent", "helpful", "thank", "thanks", "agree"),
    "negative": ("wrong", "error", "unacceptable", "failed", "disagree", "bad"),
    "formal": ("therefore", "however", "consequently", "furthermore", "pursuant", "hereby"),
}


def classify(text):
    matches = {key: {w: len(re.findall(r"(?<!\w)" + re.escape(w) + r"(?!\w)", text, re.I))
                     for w in words} for key, words in LEXICONS.items()}
    scores = {key: sum(hits.values()) for key, hits in matches.items()}
    max_score = max(scores.values(), default=0)
    labels = sorted(k for k, v in scores.items() if v == max_score and v > 0)
    return {"labels": labels or ["unclassified"], "counts": scores,
            "matched_terms": {k: {w: n for w, n in hits.items() if n} for k, hits in matches.items()},
            "method": "English lexicon counts; context, intent, and sarcasm are not inferred"}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("file", type=Path)
    a = p.parse_args()
    print(json.dumps(classify(a.file.read_text(encoding="utf-8")), indent=2))


if __name__ == "__main__":
    main()
