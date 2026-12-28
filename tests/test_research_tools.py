import sys
import unittest
from research_tools import (embedding_similarity, batch_test_runner, behavioral_drift,
                            tone_classifier, output_mutation, latency_tracker, audio_text_alignment)


class TestResearchTools(unittest.TestCase):
    def test_cosine(self):
        self.assertAlmostEqual(embedding_similarity.cosine([1,2],[2,4]),1)
        self.assertEqual(embedding_similarity.cosine([1,0],[0,1]),0)
        with self.assertRaises(ValueError): embedding_similarity.cosine([0],[1])

    def test_batch(self):
        row=batch_test_runner.execute("test",[sys.executable,"-c","import sys; print(sys.stdin.read())"],5)
        self.assertEqual(row["status"],"ok")
        self.assertEqual(row["output"].strip(),"test")
        self.assertGreaterEqual(row["latency_ms"],0)

    def test_drift(self):
        result=behavioral_drift.compare([{"case_id":"x","output":"one"}],[{"case_id":"x","output":"one two"},{"case_id":"y","output":"unmatched"}])
        self.assertEqual(result["mean_paired_delta"]["words"],1)
        self.assertEqual(result["comparison_only"],["y"])

    def test_tone(self):
        self.assertEqual(tone_classifier.classify("Perhaps, perhaps.")["labels"],["tentative"])
        self.assertEqual(tone_classifier.classify("unmarked")["labels"],["unclassified"])

    def test_mutation(self):
        row=output_mutation.compare("é".encode(),"e\u0301".encode())
        self.assertFalse(row["identical_bytes"])
        self.assertTrue(row["nfc_equal"])
        self.assertIsNone(output_mutation.compare(b"x",b"x")["first_different_byte"])

    def test_latency(self):
        result=latency_tracker.summarize([{"latency_ms":1},{"latency_ms":3},{"latency_ms":10,"status":"timeout"}])
        self.assertEqual(result["groups"]["unspecified"]["p50_ms"],2)
        self.assertEqual(result["skipped"],1)

    def test_audio_alignment(self):
        row=audio_text_alignment.align("one two three","one four three")
        self.assertEqual(row["counts"]["substitution"],1)
        self.assertAlmostEqual(row["word_error_rate"],1/3)
        self.assertIsNone(audio_text_alignment.align("","hi")["word_error_rate"])


if __name__=="__main__":
    unittest.main()
