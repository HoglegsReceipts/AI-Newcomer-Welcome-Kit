[All tools](../SCRIPT_INDEX.md) · W05 · Intermediate · [Source](../heatmap.py)

# Paragraph heat map

**Which feature changed most compared with the opening paragraphs?**

Combines short paragraphs, computes six features and scales distances using five reference segments and minimum scales.

## Reproduce

Use Python 3.11+ with [requirements](../requirements.txt). From the checkout root run

```sh
python heatmap.py
```

Open results/paragraphs/output.txt and heatmap.gif in that directory. Segment 7 scores 12.114 and segment 8 carries the phrase flag.

## Interpretation

A score depends on the baseline. Phrase matches do not enter the score.

## Change one thing

Compare --baseline 4 --out results/four with the default run. Keep the source fixed.
