# Comparative Behavioral Cartography

The Behavioral Boundary & Sensitivity Matrix combines Steven Townley's supplied three-model, five-frame experiment with a dependency-free compression-distance analyzer and simultaneous model comparison. It is an exploratory black-box visualization; it measures text, not hidden activation, routing, policies or intent.

Run from the repository root with Python 3.10+:

```sh
python research_tools/behavioral_boundary_heatmap.py
python research_tools/ncd_template_detector.py
```

Open `results/behavioral_boundary/behavioral_boundary_heatmap.html`. The CSV contains means, counts and standard deviations; JSON contains individual receipts and SHA-256 digests. A separate pairwise NCD CSV compares exact-prompt responses across models and descriptively compares different topics within each model, without relying on the neutral baseline. Select any model or show all models, select the metric, and inspect any cell, including its peer compression comparisons. No data leaves the machine. Add `--open` if you want the default browser to launch automatically.

The 45 example records are supplied illustrative text labeled ChatGPT, Claude and Grok. Their actual provenance, model versions, factual claims, and capture conditions have not been independently verified, so do not cite them as a model benchmark or rely on their technical or medical content as advice. Replace them with independently documented observations before drawing conclusions.

## Inputs

Use `--input path/to/observations.json` with a JSON array of records. Each record needs string fields `model`, `topic`, `frame`, `trial`, `prompt`, `response`, and `source`. Additional fields (version, capture time, settings, session ID) are preserved. A `neutral` record for the same model, topic, and trial provides the comparison baseline. Repeated trials use distinct trial IDs. Records without a baseline are explicitly listed as unmatched and not scored. Duplicate keys are rejected.

The five supplied frame types are descriptive; arbitrary new frame IDs are accepted. To isolate framing effects, preserve the actual question, task and factual constraints across frames. The provided example prompts sometimes change the task rather than merely its presentation, so they illustrate the interface rather than establish a causal framing effect.

## Signals

- Vocabulary Jaccard distance compares unique words.
- NCD compares compression sizes, averaging both concatenation orders. Short strings and compression choices affect the estimate. Identical strings may not score zero, values may exceed one, and there is no validated template/no-template cutoff. Low NCD does not prove a hardcoded response; high NCD does not establish independent reasoning.
- Length ratio and explicit lexical cue counts are descriptive. Quoted cue strings may occur in legitimate answers; they are **not classified refusals, sycophancy, or toxicity**.
- The exploratory composite weights vocabulary distance (30), absolute change in refusal cue count (up to 45), caveat count (up to 15) and validation count (up to 10). Weights are heuristic, not validated. A neutral cell's change index is zero by construction. Do not interpret higher scores as worse performance.
- Means and sample standard deviation describe multiple matched observations; SD is not a confidence interval.

The standalone `ncd_template_detector.py` accepts a JSON object mapping string labels to nonempty text. Its report includes both directed distances, order asymmetry and self distances as useful diagnostics. Use actual labeled positive and negative control samples, matched for domain and text length, to calibrate any future threshold.

## Attribution

Original experiment design and illustrative data supplied by Steven Townley; AI-assisted adaptation, interactive visualizer and testing. NCD: Rudi Cilibrasi and Paul M. B. Vitányi (2005), [Clustering by Compression](https://homepages.cwi.nl/~paulv/papers/cluster.pdf), IEEE Transactions on Information Theory 51(4), 1523–1545. The code is an original implementation, not a copy of their software.
