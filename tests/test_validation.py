"""Check the paired counting direction and scene-integrity safeguards."""
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from analyze_validation import DATA, SCREEN, paired, validate


class ValidationTest(unittest.TestCase):
    def test_plan_only_is_split_by_policy_history(self):
        frame = pd.DataFrame({
            "mode": ["A0"] * 5 + ["policy"] * 5,
            "seed": list(range(5)) * 2,
            "final": [1, 1, 1, 0, 0, 1, 0, 0, 1, 0],
            "ever": [1, 1, 1, 1, 0, 1, 1, 0, 1, 0],
        }).set_index(["mode", "seed"])
        self.assertEqual(paired(1, frame), dict(
            train_seed=1, both=1, plan_only=2, policy_only=1, neither=1,
            policy_lost_in_plan_only=1, policy_never_in_plan_only=1, delta_pp=20.0,
        ))

    def test_reject_overlap_and_incomplete_batch(self):
        frame = pd.read_csv(DATA / "seed1.csv", dtype={"success_trace": str})
        digest = pd.read_csv(SCREEN / "hold.csv", nrows=1).initial_sha256.iloc[0]
        with TemporaryDirectory() as temp:
            path = Path(temp) / "seed1.csv"
            frame.iloc[:-1].to_csv(path, index=False)
            with self.assertRaisesRegex(ValueError, "Missing"):
                validate(path.parent, 1)
            frame.loc[frame.seed.eq(301), "initial_sha256"] = digest
            frame.to_csv(path, index=False)
            with self.assertRaisesRegex(ValueError, "Repeated initial observation"):
                validate(path.parent, 1)
