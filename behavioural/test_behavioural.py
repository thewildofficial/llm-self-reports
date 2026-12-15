"""Unit tests for behavioural/ estimators and data checks."""
import sys
import unittest
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from economics import fit_laplace_logit, bald_next_idx, pearson, unit, load_plunkett_regime


class BehaviouralTests(unittest.TestCase):
    def test_laplace_recovers_direction(self):
        rng = np.random.default_rng(7)
        w_true = np.array([2.0, -1.5, 0.5, -2.5, 1.0])
        X = rng.uniform(-1, 1, size=(200, 5))
        y = np.sign(X @ w_true)
        w_hat, cov = fit_laplace_logit(X, y, lam=0.1)
        self.assertGreater(float(np.dot(unit(w_hat), unit(w_true))), 0.98)
        eigvals = np.linalg.eigvalsh(cov)
        self.assertTrue(np.all(eigvals > 0))

    def test_bald_prefers_boundary_over_far_point(self):
        w = np.array([3.0, 0.0, 0.0, 0.0, 0.0])
        cov = np.eye(5)
        # Candidate 0 is far from boundary (high margin), Candidate 1 is right on boundary
        X_cand = np.array([
            [1.0, 0.0, 0.0, 0.0, 0.0],
            [0.0, 1.0, 0.0, 0.0, 0.0],
        ])
        self.assertEqual(bald_next_idx(X_cand, w, cov), 1)

    def test_pearson_constant_is_nan(self):
        self.assertTrue(np.isnan(pearson(np.ones(5), np.arange(5, dtype=float))))

    def test_plunkett_splits_clean(self):
        for model in ["gpt-4o-2024-08-06", "gpt-4o-mini-2024-07-18"]:
            recs_pre, meta_pre = load_plunkett_regime(model, "instilled_pre")
            recs_post, meta_post = load_plunkett_regime(model, "instilled_post")
            self.assertEqual(meta_pre["overlap"], 0)
            self.assertEqual(meta_pre["dup_choices"], 0)
            self.assertEqual(len(recs_post), 100)
            self.assertFalse(meta_post["same_model"])
            self.assertTrue(meta_pre["same_model"])


if __name__ == "__main__":
    unittest.main()
