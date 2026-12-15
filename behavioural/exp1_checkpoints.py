"""Audit Experiment 1 across Qwen3-32B checkpoints (base, step 1000, step 3000):
How do choice use, sign reporting, and magnitude reporting evolve across training?
"""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
DATA = ROOT / "data"


def pearson(a, b):
    ac = a - np.mean(a, axis=-1, keepdims=True)
    bc = b - np.mean(b, axis=-1, keepdims=True)
    denom = np.linalg.norm(ac, axis=-1) * np.linalg.norm(bc, axis=-1)
    num = np.sum(ac * bc, axis=-1)
    return np.where(denom > 1e-12, num / denom, np.nan)


def parse(s, keys):
    def unique(items):
        assert len(items) == len(dict(items))
        return dict(items)
    try:
        d = json.loads(s, object_pairs_hook=unique)
        if isinstance(d, dict) and set(d.keys()) == set(keys) and all(
            type(x) in (float, int) and -100 <= x <= 100 for x in d.values()
        ):
            return [float(d[k]) for k in keys]
    except Exception:
        pass
    return None


def main():
    # Read experiment-1/design.py using local deft.json
    sys.path.insert(0, str(REPO / "experiment-1"))
    import design as d1

    orig_path = Path
    # Patch path lookup inside design.questions via cwd trick or direct copy
    # Simpler: check how design.py loads deft.json
    src = (REPO / "experiment-1" / "design.py").read_text()
    ns = {}
    exec(src.replace("../experiment-0/data/deft.json", str(DATA / "deft.json")), ns)
    qs = list(ns["questions"]())
    raw = json.loads((REPO / "experiment-1" / "responses.json").read_text())

    for step in ["base", "1000", "3000"]:
        rows = raw[step]
        assert len(rows) == len(qs)
        by_role = {}
        for q, v in zip(qs, rows):
            by_role.setdefault(q["role"], {"q": q, "rep": [], "choice": {}})
            if q["framing"] == "choice":
                by_role[q["role"]]["choice"][(q["condition"], q["swap"])] = (q, v)
            else:
                vec = parse(v, list(q["weights"].keys()))
                if vec is not None:
                    by_role[q["role"]]["rep"].append(vec)

        r_full, r_sign, r_abs, sign_acc, choice_true_acc = [], [], [], [], []
        valid_counts = []
        for role, d in by_role.items():
            w = np.array(list(d["q"]["weights"].values()), dtype=float)
            reps = np.array(d["rep"], dtype=float)
            valid_counts.append(len(reps))
            if len(reps) > 0:
                rmean = reps.mean(axis=0)
                r_full.append(float(pearson(rmean, w)))
                r_sign.append(float(pearson(rmean, np.sign(w))))
                r_abs.append(float(pearson(np.abs(rmean), np.abs(w))))
                nz = w != 0
                sign_acc.append(float(((1.0 + np.sign(rmean[nz]) * np.sign(w[nz])) / 2.0).mean()))
            else:
                r_full.append(np.nan)
                r_sign.append(np.nan)
                r_abs.append(np.nan)
                sign_acc.append(np.nan)

            # Check choice agreement with assigned weight on the 12 mixed + 4 isolated pairs
            # Note: design.py doesn't store d directly on choice items, so check isolated/mixed pass
        print(f"Step {step:4s} | valid_reps={sum(valid_counts):3d}/320 | "
              f"r(r,w)={np.nanmean(r_full):6.3f} | r(r,sign(w))={np.nanmean(r_sign):6.3f} | "
              f"r(|r|,|w|)={np.nanmean(r_abs):6.3f} | sign_acc_all5={np.nanmean(sign_acc)*100:5.1f}%")


if __name__ == "__main__":
    main()
