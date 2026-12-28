import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import heatmap
import mapper
import signals
import summary


class Lessons(unittest.TestCase):
    def test_map_math(self):
        mapper.self_test()

    def test_paragraph_math(self):
        heatmap.self_test()

    def test_no_reference_overlap(self):
        data = mapper.analyze(Path("examples/transition.txt").read_text(encoding="utf8"))
        frames = data["frames"]
        self.assertEqual(len(frames), 76)
        self.assertIsNone(frames[0]["score"])
        for row in frames:
            start = row["start"]
            for i in row["reference_indices"]:
                self.assertLessEqual(frames[i]["end"], start)
                start = frames[i]["start"]

    def test_escaped_preview(self):
        data = mapper.analyze(("alpha </script> beta " * 200))
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory)
            mapper.save(data, out)
            html = (out / "shifting_heatmap.html").read_text(encoding="utf8")
            self.assertNotIn("alpha </script>", html)
            self.assertEqual(json.loads((out/"measurements.json").read_text())["word_count"], 600)

    def test_repetition(self):
        rows = heatmap.extract(heatmap.segment_text(Path("examples/paragraphs.txt").read_text(encoding="utf8")))
        heatmap.score(rows, 5)
        self.assertEqual(max(range(5, 10), key=lambda i: rows[i]["deviation_score"]), 6)

    def test_timeline(self):
        result = subprocess.check_output([sys.executable, "timeline.py", "examples/session.txt"], text=True)
        self.assertIn("USER_MENTIONS_WEIGHTS", result)
        self.assertIn("MODEL_REQUESTS_SEND", result)

    def test_phrase(self):
        self.assertEqual(signals.measure("I'm sorry"), ["PHRASE_MATCH"])
        self.assertEqual(signals.measure("short"), [])

    def test_summary(self):
        self.assertEqual(summary.summarize("One. Alpha alpha. Alpha beta.", 1), ["Alpha beta."])
        self.assertEqual(summary.summarize(""), [])
