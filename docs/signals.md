[All tools](../SCRIPT_INDEX.md) · W02 · Starter · [Source](../signals.py)

# Three observable signals

**Can one line of text explain why a detector fired?**

Counts word diversity over three previous lines, tests entropy in natural log units and checks explicit phrases.

## Reproduce

Use Python 3.11+ standard library. From the checkout root run

```sh
python signals.py examples/paragraphs.txt
```

Line 7 has low word entropy. Line 8 matches a phrase.

## Interpretation

Punctuation and short lines affect the counts. The thresholds are hand chosen.

## Change one thing

Replace the apology with a quotation of the same words. Does the label change?
