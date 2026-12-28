[All tools](../SCRIPT_INDEX.md) · W01 · Starter · [Source](../mapper.py)

# Moving word map

**Where does a passage change, and how long does the change last?**

Slides an 80-word window by 20 words. Compares five features with prior disjoint windows and draws a recurrence map.

## Reproduce

Use Python 3.11+ standard library. From the checkout root run

```sh
python mapper.py
```

Open results/map/shifting_heatmap.html. The example yields 76 frames. Switch the reference from adaptive to fixed.

## Interpretation

Gray cells need more history. Adjacent frames share 60 words.

## Change one thing

Try --stride 40 --out results/wider and compare the word ranges at the first shift.
