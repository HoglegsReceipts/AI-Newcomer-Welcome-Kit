# First session

Extract the entire archive. Open the directory containing mapper.py. Check `python --version`. On macOS or Linux you may need `python3`. On Windows try `py`. Use Python 3.11 or newer.

## First pass · the smallest experiment

Run `python timeline.py examples/session.txt`. The output preserves the four lines. The two labels come from literal patterns in the script. Open [timeline.py](timeline.py) and find the words that produced each label.

Next run `python signals.py examples/paragraphs.txt`. Count the labels for lines 7 and 8. Then run `python summary.py examples/paragraphs.txt`. Did the summary keep the part you thought was most interesting?

## Second pass · maps

Run `python mapper.py`. Open the generated HTML from the filesystem. Gray areas at the start are expected because the reference needs four disjoint earlier windows. No network connection is needed to view the map.

For the GIF and the complete tests, create a virtual environment with `python -m venv .venv`. In Windows PowerShell run `.\\.venv\\Scripts\\Activate.ps1`. In a macOS or Linux shell run `source .venv/bin/activate`. Then run

```sh
python -m pip install -r requirements.txt
python heatmap.py
python -m unittest discover -s tests
```

If PowerShell blocks activation, use `.\\.venv\\Scripts\\python.exe` in place of python. Package installation needs internet access or an existing package cache.

## Bring a sample

Use a copy of plain UTF-8 text from one speaker. Separate paragraphs with blank lines. Avoid names and confidential conversations. Run `python mapper.py --input sample.txt --out results/my-map`. The default needs at least 80 words. For longer files increase the stride or split at a documented boundary. The generated HTML includes source excerpts.

Continue to the [lab](docs/lab.md).
