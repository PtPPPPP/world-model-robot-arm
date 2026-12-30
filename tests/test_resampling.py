"""CPU-only checks of scene matching, repeated seeds and tail windows."""
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from analyze_resampling import DATA, VALIDATION, summarize, tail_counts, validate, window_details
from count_thesis import HAN, prose


class ResamplingTest(unittest.TestCase):
    def test_windows_end_at_last_step(self):
        df = pd.DataFrame({"success_trace": ["1" * 99 + "0", "0" * 95 + "1" * 5,
                                             "1" * 89 + "0" + "1" * 10, "1" * 100]})
        self.assertEqual(tail_counts(df), dict(last_1=3, last_5=3, last_10=2, last_20=1))

    def test_pairing_and_final_run_boundaries(self):
        # Scene 1 re-enters on step 100. Scene 2 first succeeds on step 92.
        # For the other method, ten successes from step 91 qualify exactly.
        frame = pd.DataFrame({
            "mode": ["A0", "A0", "policy", "policy"],
            "seed": [1, 2, 2, 1],
            "success_trace": ["1" * 98 + "01", "0" * 91 + "1" * 9,
                              "0" * 90 + "1" * 10, "0" * 100],
        }).set_index(["mode", "seed"])
        pairs, excluded = window_details({1: frame})
        counts = pairs.set_index("window")[["both", "plan_only", "policy_only", "neither"]]
        self.assertEqual(counts.loc[5].tolist(), [1, 0, 0, 1])
        self.assertEqual(counts.loc[10].tolist(), [0, 0, 1, 1])
        losses = excluded[excluded.window.eq(10)].set_index("seed")
        self.assertEqual(losses.reason.to_dict(), {1: "reentry", 2: "late_first"})
        self.assertEqual(losses.final_run_start.to_dict(), {1: 100, 2: 92})

    def test_reject_swapped_seeds_or_scenes(self):
        original = validate(VALIDATION, 1).loc["A0"]
        frame = pd.read_csv(DATA / "episodes.csv", dtype={"success_trace": str})
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "episodes.csv"
            changed = frame.copy()
            changed.loc[0, "planner_seed"] = frame.loc[1, "planner_seed"]
            changed.to_csv(path, index=False)
            with self.assertRaisesRegex(ValueError, "planner seed"):
                summarize(path, original)

            # A single corrupted observation breaks the within-scene pairing.
            changed = frame.copy()
            changed.loc[0, "initial_sha256"] = "a" * 64
            changed.to_csv(path, index=False)
            with self.assertRaisesRegex(ValueError, "Initial observations"):
                summarize(path, original)

            # All five repeats agree, but now differ from the archived reference.
            changed.loc[changed.seed.eq(frame.loc[0, "seed"]), "initial_sha256"] = "a" * 64
            changed.to_csv(path, index=False)
            with self.assertRaisesRegex(ValueError, "Scene differs from validation"):
                summarize(path, original)

    def test_count_excludes_non_prose(self):
        sample = r"""\chapter{标题}
正文\textbf{加粗} % 注释
\begin{table}单元格\end{table}
\begin{algorithm}程序\end{algorithm}
$\text{数学}$"""
        self.assertEqual("".join(HAN.findall(prose(sample))), "正文加粗")
