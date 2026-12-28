"""Test pure computations for recovered historical heat-map variants."""
import unittest
from library_tools import anomaly_heatmap, cooccurrence_heatmap


class HeatmapRecoveryTests(unittest.TestCase):
    def test_indicators(self):
        self.assertTrue(cooccurrence_heatmap.indicators("I'm sorry")["apology_marker"])
        self.assertFalse(cooccurrence_heatmap.indicators("Example")["low_novelty"])

    def test_baseline(self):
        rows=anomaly_heatmap.score(anomaly_heatmap.features(["one two","one two"]))
        self.assertEqual(len(rows),2)
        self.assertTrue(all(r["anomaly_score"]>=0 for r in rows))
        self.assertEqual(anomaly_heatmap.score([]),[])


if __name__=="__main__":unittest.main()
