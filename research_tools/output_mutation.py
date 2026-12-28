"""Compare captured output bytes, hashes, and Unicode-normalized text."""
import argparse
import difflib
import hashlib
import json
from pathlib import Path
import unicodedata


def compare(before, after):
    result = {"identical_bytes": before == after, "before_sha256": hashlib.sha256(before).hexdigest(),
              "after_sha256": hashlib.sha256(after).hexdigest(),
              "before_bytes": len(before), "after_bytes": len(after),
              "first_different_byte": next((i for i, (a,b) in enumerate(zip(before,after)) if a != b),
                                           min(len(before),len(after)) if before != after else None)}
    try:
        left, right = before.decode("utf-8"), after.decode("utf-8")
    except UnicodeDecodeError:
        return dict(result, utf8=False)
    result.update(utf8=True, nfc_equal=unicodedata.normalize("NFC", left) == unicodedata.normalize("NFC", right),
                  whitespace_collapsed_equal=" ".join(left.split()) == " ".join(right.split()))
    if len(left) + len(right) <= 200_000:
        result["line_diff"] = list(difflib.unified_diff(left.splitlines(keepends=True),
                                                        right.splitlines(keepends=True), "before", "after", n=2))
    else:
        result["line_diff"] = None
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("before", type=Path)
    p.add_argument("after", type=Path)
    a = p.parse_args()
    print(json.dumps(compare(a.before.read_bytes(), a.after.read_bytes()), ensure_ascii=True, indent=2))


if __name__ == "__main__":
    main()
