"""Optional comparison with separately obtained accepted-summary records."""
import math
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import reproduce


@unittest.skipUnless(os.environ.get("CVIS_SUMMARY_DIR"), "external summaries not supplied")
class ExternalTableTest(unittest.TestCase):
    def test_eight_table_rows(self):
        data = Path(os.environ["CVIS_SUMMARY_DIR"])
        population, runs, matched, events = reproduce.load(data)
        actual = reproduce.build_table(population, runs, matched)
        expected = reproduce.read(data / "table1_reference.csv")
        self.assertEqual(len(actual), 8)
        self.assertEqual(len(expected), 8)
        integers = ("videos", "central_all_BAD_frames", "central_qualifying_frames",
                    "central_positive_videos", "central_contributing_videos")
        floats = ("RGB_native_q_loss", "thermal_native_q_loss",
                  "central_frame_weighted_fraction", "central_equal_contributor_video_mean")
        for row, reference in zip(actual, expected):
            self.assertEqual((row["scope"], row["tracker"]),
                             (reference["scope"], reference["tracker"]))
            for key in integers:
                self.assertEqual(row[key], int(reference[key]), (row["tracker"], key))
            for key in floats:
                self.assertTrue(math.isclose(row[key], float(reference[key]),
                                             rel_tol=1e-11, abs_tol=1e-12),
                                (row["tracker"], key))


if __name__ == "__main__":
    unittest.main()
