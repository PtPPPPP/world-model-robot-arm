"""Run from the project root with .venv/bin/python -m unittest discover -s tests."""
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from screen_planner import math, planner, select_modes


class MockModel:
    def Q(self, z, a, task, return_type):
        if return_type != "all":
            raise AssertionError("Expected all logits before aggregation")
        return z


class PlannerTest(unittest.TestCase):
    def setUp(self):
        cfg = SimpleNamespace(num_q=5, mpc=True, num_bins=3, vmin=-1, vmax=1)
        self.agent = SimpleNamespace(cfg=cfg, model=MockModel())

    @torch.no_grad()
    def test_scores_and_rng(self):
        logits = torch.randn(5, 512, 3)
        values = math.two_hot_inv(logits, self.agent.cfg)
        mean = values.sum(0) / 5
        std = (((values - mean) ** 2).sum(0) / 5 + 1e-8).sqrt()
        for mode, beta in zip(["A1", "A2", "A3", "A4"], [0, 0.25, 0.5, 1]):
            with self.subTest(mode=mode):
                torch.manual_seed(110)
                with planner(self.agent, mode):
                    score = self.agent.model.Q(logits, None, None, return_type="avg")
                    torch.testing.assert_close(score, mean - beta * std)
                    self.assertEqual(score.shape, (512, 1))
                self.assertNotIn("Q", vars(self.agent.model))
                after = torch.rand(4)
                torch.manual_seed(110)
                torch.randperm(5)
                torch.testing.assert_close(after, torch.rand(4))

    def test_select_modes(self):
        self.assertEqual(select_modes(), ["A0", "A1", "A2", "A3", "A4", "policy"])
        self.assertEqual(select_modes(probe=True), ["A0", "hold"])
        self.assertEqual(select_modes(primary=True), ["A0", "policy"])
        with self.assertRaises(ValueError):
            select_modes(probe=True, primary=True)

    def test_original_and_policy(self):
        for mode in ["A0", "policy", "hold"]:
            with planner(self.agent, mode):
                self.assertEqual(self.agent.cfg.mpc, mode != "policy")
                self.assertNotIn("Q", vars(self.agent.model))
            self.assertTrue(self.agent.cfg.mpc)

    def test_training_call_is_rejected_and_restored(self):
        with self.assertRaises(RuntimeError), planner(self.agent, "A1"):
            self.agent.model.Q(None, None, None, return_type="avg")
        self.assertNotIn("Q", vars(self.agent.model))
