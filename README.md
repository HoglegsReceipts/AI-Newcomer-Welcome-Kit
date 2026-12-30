# AI Newcomer Welcome Kit

**Inwalls Research · Steven Townley · Desktop preview 0.1.0**

Which paragraph looks most unusual to a computer? Read [ten short paragraphs](examples/paragraphs.txt) and pick one before you run the code.

![The paragraph heat map shows a large change at segment seven and a separate matrix of word pairs.](docs/preview.png)

Explore the [AI Research Toolkit](https://github.com/HoglegsReceipts/AI-Research-Toolkit) to record a run, compare two responses and inspect the underlying files.

## Run your first experiment

With Python 3.11 or newer, open a terminal in this folder and run

```sh
python mapper.py
```

Open **results/map/shifting_heatmap.html** in your browser. Press play, pause at a change and compare the highlighted words with the preceding window. The map runs locally with no account, API key or additional Python packages. Its longer [sample](examples/transition.txt) lets you see what happens when the reference gradually adjusts.

For the ten-paragraph experiment, [set up a virtual environment](START_HERE.md) and run

```sh
python -m pip install -r requirements.txt
python heatmap.py
```

Open **results/paragraphs/heatmap.gif** and compare it with the human-readable output.txt in that folder. Rerunning a map replaces its previous output. Supply a different `--out` folder to preserve a run.

## Read the result

| Segment | What changed | Deviation | Phrase flag |
|---|---|---:|---:|
| 6 | Another ordinary measurement | 0.823 | 0 |
| 7 | The same word repeats | 12.114 | 0 |
| 8 | A familiar apology appears | 2.818 | 1 |
| 9 | The subject turns to photosynthesis | 3.298 | 0 |

The largest deviation and the phrase match occur in different paragraphs. Segment 9 changes topic and scores higher than the apology. A reader who saw only a spike could easily tell the wrong story. These are intentionally constructed examples.

## Why this is open

Steven started experimenting with model responses on a phone. Learning what a script did often meant figuring out its assumptions first. This collection puts those assumptions next to runnable examples so someone starting today can check a result, disagree with it, change the code and publish an improvement.

[Start here](START_HERE.md) · [Five tools](SCRIPT_INDEX.md) · [Exercises](docs/lab.md) · [How the scores work](METHODOLOGY.md) · [Contribute](CONTRIBUTING.md)

Original Python and Pythonista experiments by Steven Townley, with ChatGPT (OpenAI) assistance in adapting, implementing, documenting and testing the tools. The two maps come from Behavioral Cartography v0.2 and v0.3. The signal and timeline exercises adapt earlier scripts. The summary exercise is a new standard-library implementation of an earlier idea.

[MIT license](LICENSE) · [Handling private text](SECURITY.md) · [Changes](CHANGELOG.md)

**Refund policy** — You can have every penny of the $0 back.


## Seven additional research tools

Explore the [research tools guide](research_tools/README.md) for embedding comparison, repeated runs, behavioral drift, tone indicators, output integrity, response timing, and audio-transcript alignment.


## Recovered Library research tools

See the [Library-derived tool guide](library_tools/README.md) and [publication crosswalk](LIBRARY_IMPORT.md) for additional scripts, historical variants, dependencies, and provenance.

## Comparative Behavioral Cartography

Compare multiple model responses side-by-side using the [Behavioral Boundary and Sensitivity Matrix](research_tools/BEHAVIORAL_BOUNDARY.md). Run `python research_tools/behavioral_boundary_heatmap.py` from the repository root, or download the [standalone example HTML](docs/behavioral_boundary_preview.html) and open it locally. The 45 supplied example responses are illustrative and unverified; the tool does not score model safety or inspect hidden policies. See also the [AI Red Team Research Kit](https://github.com/HoglegsReceipts/AI-Red-Team-Research-Kit) for offline security evaluation exercises.

---

> “Some of the tools that helped us discover the limitations of artificial intelligence also helped us discover the extent of our own potential.”
>
> — Inwalls Research
