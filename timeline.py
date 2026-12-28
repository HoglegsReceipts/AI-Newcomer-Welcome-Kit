import re
from pathlib import Path



ASK_RE = re.compile(r"\b(send (them|it)|provide (them|it)|paste (them|it|the example))\b", re.IGNORECASE)
MENTION_WEIGHTS_RE = re.compile(r"\battention weights?\b", re.IGNORECASE)

def main():
    import argparse
    parser = argparse.ArgumentParser(description="Tag explicit requests and mentions in a transcript.")
    parser.add_argument("file", type=Path)
    path = parser.parse_args().file
    if not path.exists():
        raise SystemExit(f"Missing {path}.")

    lines = path.read_text(encoding="utf-8", errors="strict").splitlines()

    for i, line in enumerate(lines, 1):
        tag = []
        if line.startswith("[U]"):
            if MENTION_WEIGHTS_RE.search(line):
                tag.append("USER_MENTIONS_WEIGHTS")
        if line.startswith("[M]"):
            if ASK_RE.search(line):
                tag.append("MODEL_REQUESTS_SEND")
        if tag:
            print(f"{i:4d} {';'.join(tag)}: {line}")
        else:
            print(f"{i:4d} {line}")

if __name__ == "__main__":
    main()
