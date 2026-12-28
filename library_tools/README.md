# Library-derived research collection

These scripts are recovered research tools and historical variants, not replacements for the core repository tools. Some are experimental and have fixed-file workflows; use a disposable working copy. Python 3.11+ is recommended. Install only the optional dependencies required for the chosen script. Do not publish inputs, logs, report outputs, recovered artifacts, tokens, personal data or credentials. Use authorized local test material. Results are observational; heuristic flags, scores, and common identifiers do not establish causality or unauthorized access.

Each source was syntax-checked. The documented self-tests and recovery regression tests passed where dependencies were available. Optional dependencies and iOS-only interfaces were not exhaustively tested. Reconstructed sources are labeled, rather than presented as exact historical code.

| Script | Purpose | Provenance / changes |
|---|---|---|
| [`behavioral_telescope.py`](behavioral_telescope.py) | Interactive HTML heat-map of adjacent response feature shifts | behavioral_telescope.py. Source retained; syntax checked only. |
| [`cooccurrence_heatmap.py`](cooccurrence_heatmap.py) | Word-neighborhood heat map with entropy, vocabulary novelty and apology markers | Real heat map for grok by grok.py; Old heat map.txt. Merged same algorithm variants; user-selected label; corrected undefined function and reframed unsupported causal labels. |
| [`extractive_text_analyzer.py`](extractive_text_analyzer.py) | TextRank summary, TF-IDF keywords, readability, and line-by-line markers | Complete but in completed .txt. Extracted independent NLP implementation; requires preinstalled NLTK datasets and dependencies; no runtime download. |
| [`readability_summary.py`](readability_summary.py) | Gensim-style extractive summary, keyword extraction and multiple readability metrics | Summary.txt. Replaced obsolete Gensim summarization import with Summa; removed automatic administrator relaunch; syntax checked. |
| [`anomaly_heatmap.py`](anomaly_heatmap.py) | Whole-document baseline z-score anomaly analysis and co-occurrence map | Claude Heat Map for models .pdf. Reconstructed PDF code with OCR/line-break damage; original concept, not byte-identical. |

## Usage

Run from a disposable copy or a working directory containing only synthetic or authorized inputs. The legacy fixed-file tools document their expected filenames near the top of the source. Use `--help` for CLI tools. Install individual dependencies as required rather than installing the entire optional list by default.

- `python library_tools/behavioral_telescope.py --demo` — HTML comparison visualization.
- `python library_tools/cooccurrence_heatmap.py responses.txt heatmap.png --label Model-A` — co-occurrence map; requires NumPy and Matplotlib.
- `python library_tools/anomaly_heatmap.py paragraphs.txt report.json --heatmap map.png` — paragraph scores and optional map.
- `python library_tools/readability_summary.py < sample.txt` — Summa and Textstat.
- `python library_tools/extractive_text_analyzer.py < sample.txt` — TextRank/TF-IDF; NLTK datasets must already be installed; requires NLTK, NetworkX, NumPy, scikit-learn, and Textstat.

Run recovery regression tests with `python -m unittest discover -s tests -p test_library_heatmaps.py -v`.
