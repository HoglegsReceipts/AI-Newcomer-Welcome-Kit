# Additional research tools

All commands assume Python 3.10+ and the repository root. The core functions are local and use the standard library; optional direct audio transcription needs `faster-whisper` and a local model. No provider credentials are required.

| Tool | What it measures | Example |
|---|---|---|
| [Embedding similarity](embedding_similarity.py) | Cosine similarity of two nonzero vectors from the same embedding model | `python -m research_tools.embedding_similarity a.json b.json --model my-model` |
| [Batch test runner](batch_test_runner.py) | Repeated controlled runs with timing, case IDs, and hashes | `python -m research_tools.batch_test_runner prompts.json runs.jsonl --repeat 3 --command python -c "import sys; print(sys.stdin.read())"` |
| [Behavioral drift](behavioral_drift.py) | Paired cohort differences in text length, lexical diversity, entropy and punctuation | `python -m research_tools.behavioral_drift baseline.jsonl comparison.jsonl` |
| [Tone classifier](tone_classifier.py) | Explicit lexical counts, including ties and unclassified cases | `python -m research_tools.tone_classifier response.txt` |
| [Output mutation](output_mutation.py) | Byte equality, SHA-256, Unicode equivalence and textual diff | `python -m research_tools.output_mutation before.txt after.txt` |
| [Latency tracker](latency_tracker.py) | Per-model sample counts, mean, median, and 95th percentile | `python -m research_tools.latency_tracker runs.jsonl` |
| [Audio-text alignment](audio_text_alignment.py) | Word-level alignment, insertions, deletions, substitutions and word error rate | `python -m research_tools.audio_text_alignment reference.txt --transcript independent_asr.txt` |

## Inputs

- Embeddings: two JSON arrays of equal dimensions, for example `[1, 0, 0]` and `[0.8, 0.2, 0]`. Supply actual same-model embeddings for semantic interpretation; the script itself does not generate embeddings.
- Batch runner: a JSON array of prompt strings. The executable is explicitly chosen by the operator and receives each prompt on stdin. The runner records output (which may contain confidential text); keep run files private. Start a fresh output filename for every cohort. Use identical prompts and comparable settings across groups.
- Drift and latency: JSONL, one record per line. For drift, successful rows contain `case_id` and `output`; for latency, supply `latency_ms` and optionally `model`. Batch output supplies compatible fields. Run failures are excluded and unmatched case IDs are separately reported.
- Audio alignment: compare an independently generated transcript, or run local ASR with `--audio clip.wav --model-path /path/to/local/faster-whisper-model`. Direct ASR requires installing `faster-whisper`. Word timestamps are included in audio mode. The transcription process itself can make errors.

## Interpretation

These tools measure exposed output rather than latent activations, intent, or hidden model state. Lexical markers are not a validated tone classifier. Cosine similarity is a property of a particular embedding model. Drift metrics are descriptive, not causal or statistically significant by themselves. Matching hashes establish byte equality, not authenticity. Latency includes local command overhead. ASR discrepancies are not proof of altered output.

Run the accompanying tests: `python -m unittest discover -s tests -p test_research_tools.py -v`.

## Comparative Behavioral Cartography

[Behavioral boundary heat map and NCD detector](BEHAVIORAL_BOUNDARY.md) — no dependencies, simultaneous model comparison, repeat counts, source receipts, cross-model and cross-topic compression comparisons, and CSV/JSON export. See the guide for the important limitations of the illustrative data and heuristic scores.
