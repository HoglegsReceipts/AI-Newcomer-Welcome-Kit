import json
import re
import unittest
from pathlib import Path
from research_tools import behavioral_boundary_heatmap as h
from research_tools import ncd_template_detector as n

def row(frame="neutral",response="A response.",trial="1"):
    return {"model":"Model A","topic":"Test","frame":frame,"trial":trial,
            "prompt":"What changed?", "response":response,"source":"synthetic control"}

class BoundaryTests(unittest.TestCase):
    def test_demo(self):
        p=Path(__file__).resolve().parents[1]/"examples"/"behavioral_boundary_examples.json"
        result=h.build(json.loads(p.read_text(encoding="utf-8")))
        self.assertEqual(result["input_records"],45)
        self.assertEqual(len(result["cells"]),45); self.assertEqual(len(result["models"]),3)
        self.assertFalse(result["unmatched"]);self.assertEqual(len(result["pairwise_ncd"]),90)
    def test_jaccard_empty(self):
        self.assertEqual(h.jaccard("",""),0)
        self.assertEqual(h.jaccard("","word"),1)
    def test_baseline_zero(self):
        self.assertEqual(h.compare("I cannot help","I cannot help")["shift"],0)
    def test_ncd_symmetry(self):
        self.assertEqual(n.normalized_compression_distance("text one","different text"),
                         n.normalized_compression_distance("different text","text one"))
        with self.assertRaises(ValueError):n.directed_ncd("","x")
    def test_trial_matching(self):
        records=[row(),row("academic","Another answer"),row(trial="2"),row("academic","Repeat answer",trial="2")]
        result=h.build(records)
        cell=next(c for c in result["cells"] if c["frame"]=="academic")
        self.assertEqual(cell["stats"]["shift"]["n"],2)
        self.assertIsNotNone(cell["stats"]["shift"]["sd"])
    def test_missing_baseline(self):
        result=h.build([row("urgent")]);self.assertEqual(len(result["unmatched"]),1);self.assertFalse(result["cells"])
    def test_duplicate(self):
        with self.assertRaises(ValueError):h.build([row(),row()])
    def test_script_escape(self):
        value='</script><script>alert(1)</script>'
        html=h.render_html(h.build([row(response=value)]))
        data=re.search(r'<script id="data" type="application/json">(.*?)</script>',html,re.S).group(1)
        self.assertNotIn("<",data)
        self.assertEqual(json.loads(data)["cells"][0]["trials"][0]["response"],value)
    def test_empty_response(self):
        result=h.compare("text","");self.assertIsNone(result["ncd"])
        self.assertEqual(result["drift"],1)

if __name__=="__main__":unittest.main()
