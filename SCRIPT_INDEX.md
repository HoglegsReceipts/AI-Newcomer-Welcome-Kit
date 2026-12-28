# Tool index

Run from the repository root. Each guide links directly to its source.

| ID | Guide | Level | Research question |
|---|---|---|---|
| W01 | [Moving word map](docs/mapper.md) | Starter | Where does a passage change, and how long does the change last? |
| W02 | [Three observable signals](docs/signals.md) | Starter | Can one line of text explain why a detector fired? |
| W03 | [Conversation timeline](docs/timeline.md) | Starter | Who first mentioned a topic and who asked for an example? |
| W04 | [Extractive summary](docs/summary.md) | Starter | Can a short digest preserve the words of the source? |
| W05 | [Paragraph heat map](docs/heatmap.md) | Intermediate | Which feature changed most compared with the opening paragraphs? |

## Additional research tools

| ID | Tool | Research question |
|---|---|---|
| W06 | [embedding_similarity](research_tools/embedding_similarity.py) | How close are same-model embedding vectors? |
| W07 | [batch_test_runner](research_tools/batch_test_runner.py) | How repeatable are controlled runs? |
| W08 | [behavioral_drift](research_tools/behavioral_drift.py) | Which descriptive features shift across matched cohorts? |
| W09 | [tone_classifier](research_tools/tone_classifier.py) | Which explicit lexical tone indicators occur? |
| W10 | [output_mutation](research_tools/output_mutation.py) | Did captured bytes or normalized text change? |
| W11 | [latency_tracker](research_tools/latency_tracker.py) | How does measured response time vary? |
| W12 | [audio_text_alignment](research_tools/audio_text_alignment.py) | How does an independent audio transcript align with a reference? |

[Usage and interpretation guide](research_tools/README.md).


## Recovered Library research tools

See the [Library-derived tool guide](library_tools/README.md) and [publication crosswalk](LIBRARY_IMPORT.md) for additional scripts, historical variants, dependencies, and provenance.
