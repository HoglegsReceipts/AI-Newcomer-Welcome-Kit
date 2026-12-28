# Three experiments with answers

1. **Adjacency.** Copy the two marker lines in [the session](../examples/session.txt) and exchange only the speaker tags. Predict the new labels. Run the timeline again.
2. **Baseline.** Run `python heatmap.py --baseline 4 --out results/four`. Compare segment 5 against the default. Did the passage change?
3. **Overlap.** Run `python mapper.py --stride 40 --out results/stride40`. Compare frame counts with the default. Why do two adjacent frames often look alike?

<details>
<summary>Check your reasoning</summary>

1. The first two labels disappear. The rules check the role before checking the phrase.
2. Segment 5 changes from a reference to a scored observation. The words are identical in both runs.
3. The source has 1,580 words. The original 80-word windows advance 20 words, yielding 76 frames. Advancing 40 gives 38 regular windows and one final window anchored at the end. The larger stride reduces overlap, though the last step is shorter.

</details>

## Keep a research note

Record the question, source, speaker selection, exact command, prediction, observation and one competing explanation. Include one change that would disprove your first interpretation. Keep the original alongside your note.
