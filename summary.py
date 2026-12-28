"""Rank sentences by the average frequency of their longer words."""
import argparse
from collections import Counter
from pathlib import Path
import re


def summarize(text, count=3):
    if count < 1:
        raise ValueError("Choose a positive sentence count")
    sentences = re.split(r"(?<=[.!?])\s+", text.strip()) if text.strip() else []
    sentences = list(dict.fromkeys(sentences))
    words = [re.findall(r"[^\W\d_]{4,}", line.casefold()) for line in sentences]
    freq = Counter(word for row in words for word in row)
    scores = [sum(freq[word] for word in set(row)) / max(1, len(row)) for row in words]
    ranked = sorted(range(len(words)), key=scores.__getitem__, reverse=True)
    return [sentences[i] for i in sorted(ranked[:count])]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--count", type=int, default=3)
    args = parser.parse_args()
    print(*summarize(args.file.read_text(encoding="utf8"), args.count), sep="\n")
