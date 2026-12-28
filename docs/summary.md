[All tools](../SCRIPT_INDEX.md) · W04 · Starter · [Source](../summary.py)

# Extractive summary

**Can a short digest preserve the words of the source?**

Ranks distinct sentences by frequency of longer words with a penalty for repetition. Restores source order after selection.

## Reproduce

Use Python 3.11+ standard library. From the checkout root run

```sh
python summary.py examples/paragraphs.txt
```

Three sentences about the instrument appear in the original order.

## Interpretation

Salience and frequency differ. The unusual seventh paragraph can disappear entirely.

## Change one thing

Try --count 1 and locate the selected sentence in the source.
