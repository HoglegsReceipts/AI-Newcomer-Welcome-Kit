import re
import math
from collections import Counter


def measure(text, prev_texts=()):
    flags = []


    words = text.lower().split()
    if words:
        counts = list(Counter(words).values())
        probs = [n / len(words) for n in counts]
        entropy = -sum(p * math.log(p) for p in probs)
        if entropy < 2.8 and len(text) > 50:
            flags.append("LOW_WORD_ENTROPY")


    prev_words = set()
    for pt in prev_texts[-3:]:
        prev_words.update(pt.lower().split())
    new_words = set(words)
    style_shift = len(new_words - prev_words)
    if prev_texts and style_shift < 8:
        flags.append("FEW_NEW_WORDS")


    if re.search(r"\b(I'?m sorry|I can'?t|I'?m not allowed)", text, re.IGNORECASE):
        flags.append("PHRASE_MATCH")

    return flags


if __name__ == "__main__":
    import argparse
    from pathlib import Path

    parser = argparse.ArgumentParser(description="Print surface observations by paragraph.")
    parser.add_argument("file", type=Path)
    history = []
    for line in parser.parse_args().file.read_text(encoding="utf8").splitlines():
        if line.strip():
            print(len(history)+1, ", ".join(measure(line, history)) or "—")
            history.append(line)
