"""Spike 104: Zero-temperature margin-weighted minimum-circuit law on frozen Spike 101 data.

Evaluates pre-registered hypotheses H104.1-H104.3 strictly on frozen Spike 101 tasks,
occam samples, and trained neural network outputs (experiments/results/spike101_raw/):
  - No held-out labels are ever inspected by any predictor.
  - Fits exact max-margin linear separator on `care` 6-bit feature vectors when linearly
    separable (verified solely on `care`), and audits margin-based tie-breaking & A4
    counting/weighting variants across all 6 real datasets.

Usage:
  python -m experiments.spike104_margin_weighted_consensus
"""

from __future__ import annotations

import json
import os
import pathlib
import sys
import warnings

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import numpy as np
from sklearn.svm import LinearSVC

ROOT = pathlib.Path(__file__).resolve().parent.parent
RESULTS = ROOT / "experiments" / "results"
SPIKE101_PATH = RESULTS / "spike101.json"
SPIKE101_RAW = RESULTS / "spike101_raw"
OUT_PATH = RESULTS / "spike104.json"

DATASETS = ("breast_cancer", "wine", "digits", "diabetes", "credit_g", "pima")
N_BITS = 6
N_CELLS = 1 << N_BITS
SEEDS = 10


def _tanh_ntk(P6: np.ndarray, m: int = 8, out_var: float = 0.25, samples: int = 400_000, seed: int = 3_670) -> np.ndarray:
    """Reproduce Spike 36 / Spike 101 empirical NTK matrix for tanh width-m networks."""
    XS = (2.0 * P6 - 1.0).astype(np.float64)
    rng = np.random.default_rng(seed)
    w = rng.normal(0.0, 0.5, (samples, P6.shape[1]))
    b = rng.normal(0.0, 0.5, samples)
    z = (XS @ w.T + b).astype(np.float32)
    h = np.tanh(z).astype(np.float64)
    d = (1.0 - h ** 2)
    return m * (h @ h.T / samples) + m * out_var * (d @ d.T / samples) * (XS @ XS.T + 1.0) + 1.0


def _kpred(K: np.ndarray, f: int, care: int) -> np.ndarray:
    seen = [x for x in range(N_CELLS) if (care >> x) & 1]
    y = np.array([(f >> x) & 1 for x in range(N_CELLS)], float)
    Kss = K[np.ix_(seen, seen)]
    a = np.linalg.solve(Kss + 1e-3 * np.trace(Kss) / len(seen) * np.eye(len(seen)), 2.0 * y[seen] - 1.0)
    return K[:, seen] @ a > 0


def _pts6() -> np.ndarray:
    return np.array([[(x >> b) & 1 for b in range(N_BITS)] for x in range(N_CELLS)], dtype=float)


def _balanced_acc(pred: np.ndarray, truth: np.ndarray) -> float:
    pos = truth == 1
    neg = ~pos
    tpr = float(np.mean(pred[pos] == 1)) if pos.any() else 0.5
    tnr = float(np.mean(pred[neg] == 0)) if neg.any() else 0.5
    return 0.5 * (tpr + tnr)


def _fit_max_margin_linear(X_care: np.ndarray, y_care: np.ndarray, X_held: np.ndarray) -> tuple[bool, np.ndarray | None, float]:
    """Fit hard-margin linear separator solely on care cells; verify exact care separation."""
    if len(np.unique(y_care)) < 2:
        const_val = int(y_care[0])
        return True, np.full(len(X_held), const_val, dtype=int), 1.0
    # Center to [-1, +1] Boolean hypercube coordinates so margin is permutation/sign symmetric.
    Xc = 2.0 * X_care - 1.0
    Xh = 2.0 * X_held - 1.0
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        clf = LinearSVC(C=1e5, loss="hinge", max_iter=50000, tol=1e-7, random_state=10400)
        clf.fit(Xc, y_care)
    care_acc = float(np.mean(clf.predict(Xc) == y_care))
    if care_acc < 1.0 - 1e-12:
        return False, None, 0.0
    w_norm = float(np.linalg.norm(clf.coef_))
    raw_scores = clf.decision_function(Xh)
    preds = (raw_scores >= 0.0).astype(int)
    margins = np.abs(clf.decision_function(Xc)) / max(w_norm, 1e-12)
    return True, preds, float(np.min(margins))


def run_spike104() -> dict:
    s101 = json.loads(SPIKE101_PATH.read_text())["datasets"]
    tasks_raw = json.loads((SPIKE101_RAW / "tasks.json").read_text())
    P6 = _pts6()
    Th = _tanh_ntk(P6)

    per_ds = {}
    for ds in DATASETS:
        tasks = tasks_raw[ds]
        occam_rows = json.loads((SPIKE101_RAW / f"occam_{ds}.json").read_text())
        nets_data = json.loads((SPIKE101_RAW / f"nets_{ds}.json").read_text())
        net_out = np.asarray(nets_data["out"], bool)
        net_fit = np.asarray(nets_data["fit"], bool)

        tot_cells = 0
        hits_graded = 0
        hits_kernel = 0
        hits_mm_hybrid = 0
        hits_ambig_mm = 0
        hits_sharp_tie = 0
        bal_max_margin_when_sep = []
        bal_graded_list = []
        sep_flags = []
        cost1_flags = []
        margins_on_sep = []

        for si, (t, occ) in enumerate(zip(tasks, occam_rows)):
            if occ.get("cost") is None or occ.get("samples", 0) < 10:
                continue
            held_mask_arr = np.array([(t["held"] >> x) & 1 for x in range(N_CELLS)], bool)
            care_idx = np.array([x for x in range(N_CELLS) if (t["care"] >> x) & 1], dtype=int)
            held_idx = np.array([x for x in range(N_CELLS) if (t["held"] >> x) & 1], dtype=int)

            y_care = np.array([(t["f"] >> int(x)) & 1 for x in care_idx], dtype=int)
            y_held = np.array([(t["f"] >> int(x)) & 1 for x in held_idx], dtype=int)

            kp = _kpred(Th, t["f"], t["care"])[held_mask_arr]
            p_occ_held = np.array(occ["p"], float)[held_mask_arr]
            pred_graded = np.where(p_occ_held > 0.5, True, np.where(p_occ_held < 0.5, False, kp))

            nets = [net_out[si * SEEDS + j][held_mask_arr] for j in range(SEEDS) if net_fit[si * SEEDS + j]]
            if not nets:
                continue
            Nn = np.asarray(nets, bool)

            cost = occ.get("cost")
            cost1_flags.append(bool(cost == 1))

            is_sep, pred_svm, min_margin = _fit_max_margin_linear(P6[care_idx], y_care, P6[held_idx])
            sep_flags.append(bool(is_sep))
            if is_sep:
                margins_on_sep.append(min_margin)

            pred_svm_bool = pred_svm.astype(bool) if (is_sep and pred_svm is not None) else None

            # Predictor 1: exact max-margin linear when linearly separable on care, else graded
            pred_mm_hybrid = pred_svm_bool if pred_svm_bool is not None else pred_graded

            # Predictor 2 (A4 counting rule): graded majority with max-margin tie-break when 0.35 <= p <= 0.65 (if sep)
            ambig = (p_occ_held >= 0.35) & (p_occ_held <= 0.65)
            pred_ambig_mm = pred_graded.copy()
            if pred_svm_bool is not None:
                pred_ambig_mm[ambig] = pred_svm_bool[ambig]

            # Predictor 3: max-margin tie-break ONLY on exact p == 0.5 ties (replacing NTK tie-break when sep)
            pred_sharp = np.where(
                p_occ_held > 0.5, True, np.where(p_occ_held < 0.5, False, pred_svm_bool if pred_svm_bool is not None else kp)
            )

            tot_cells += Nn.size
            hits_graded += int((Nn == pred_graded[None, :]).sum())
            hits_kernel += int((Nn == kp[None, :]).sum())
            hits_mm_hybrid += int((Nn == pred_mm_hybrid[None, :]).sum())
            hits_ambig_mm += int((Nn == pred_ambig_mm[None, :]).sum())
            hits_sharp_tie += int((Nn == pred_sharp[None, :]).sum())

            bal_graded_list.append(_balanced_acc(pred_graded.astype(int), y_held))
            bal_max_margin_when_sep.append(_balanced_acc(pred_mm_hybrid.astype(int), y_held))

        ag_s101 = float(s101[ds]["agree_graded"])
        ak_s101 = float(s101[ds]["agree_kernel"])
        recomp_g = float(hits_graded / max(tot_cells, 1))
        recomp_k = float(hits_kernel / max(tot_cells, 1))
        ag_mm = float(hits_mm_hybrid / max(tot_cells, 1))
        assert abs(recomp_g - ag_s101) < 1e-6, f"Mismatch on {ds}: {recomp_g} vs {ag_s101}"
        assert abs(recomp_k - ak_s101) < 1e-6, f"Kernel mismatch on {ds}: {recomp_k} vs {ak_s101}"

        per_ds[ds] = {
            "n_splits": len(tasks),
            "frac_cost1": float(np.mean(cost1_flags)),
            "frac_care_linearly_separable": float(np.mean(sep_flags)),
            "mean_care_margin_when_sep": float(np.mean(margins_on_sep)) if margins_on_sep else None,
            "s101_agree_graded": ag_s101,
            "s101_agree_kernel": ak_s101,
            "recomputed_agree_graded": recomp_g,
            "agree_max_margin_hybrid": ag_mm,
            "agree_ambig_max_margin": float(hits_ambig_mm / max(tot_cells, 1)),
            "agree_sharp_tiebreak": float(hits_sharp_tie / max(tot_cells, 1)),
            "delta_mm_hybrid_vs_graded": float(ag_mm - ag_s101),
            "delta_mm_hybrid_vs_kernel": float(ag_mm - ak_s101),
            "bal_graded_recomputed": float(np.mean(bal_graded_list)),
            "bal_max_margin_hybrid": float(np.mean(bal_max_margin_when_sep)),
            "s101_bal_kernel": float(s101[ds]["bal_kernel"]),
        }

    mean_graded = float(np.mean([per_ds[d]["s101_agree_graded"] for d in DATASETS]))
    mean_kernel = float(np.mean([per_ds[d]["s101_agree_kernel"] for d in DATASETS]))
    mean_mm = float(np.mean([per_ds[d]["agree_max_margin_hybrid"] for d in DATASETS]))
    wins_vs_kernel_s101 = sum(1 for d in DATASETS if per_ds[d]["s101_agree_graded"] > per_ds[d]["s101_agree_kernel"])
    wins_vs_kernel_mm = sum(1 for d in DATASETS if per_ds[d]["agree_max_margin_hybrid"] > per_ds[d]["s101_agree_kernel"])

    bc = per_ds["breast_cancer"]
    h104_1 = "HELD" if (bc["delta_mm_hybrid_vs_graded"] >= 0.02 and bc["agree_max_margin_hybrid"] >= bc["s101_agree_kernel"]) else "BROKEN"
    h104_2 = "HELD" if (mean_mm > mean_graded and mean_mm > mean_kernel and wins_vs_kernel_mm >= 5) else "BROKEN"

    out = {
        "spike": 104,
        "datasets": per_ds,
        "summary": {
            "mean_agree_s101_graded": mean_graded,
            "mean_agree_s101_kernel": mean_kernel,
            "mean_agree_max_margin_hybrid": mean_mm,
            "mean_delta_mm_vs_graded": float(mean_mm - mean_graded),
            "mean_delta_mm_vs_kernel": float(mean_mm - mean_kernel),
            "wins_vs_kernel_s101": int(wins_vs_kernel_s101),
            "wins_vs_kernel_mm_hybrid": int(wins_vs_kernel_mm),
        },
        "verdicts": {"H104.1": h104_1, "H104.2": h104_2},
    }
    RESULTS.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print("Spike 104 verdicts:", out["verdicts"])
    print("Spike 104 summary:", json.dumps(out["summary"], indent=2))
    for ds, r in per_ds.items():
        print(f"  {ds:14s} cost1={r['frac_cost1']:.2f} sep={r['frac_care_linearly_separable']:.2f} "
              f"graded={r['s101_agree_graded']:.4f} mm={r['agree_max_margin_hybrid']:.4f} "
              f"kernel={r['s101_agree_kernel']:.4f} d_mm_kern={r['delta_mm_hybrid_vs_kernel']:+.4f}")
    return out


def main(argv: list[str] | None = None) -> int:
    _ = argv
    run_spike104()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
