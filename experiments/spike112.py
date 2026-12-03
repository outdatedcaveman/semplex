"""Spike 112 (pre-registered in SPIKE_112_REPORT.md): does the circuit asymmetry of Spike 108 survive control for the
recipient's own margin? Recomputes Spike 108's nets (same code and seeds, deterministic) and its rotation transfers.

  python -m experiments.spike112 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike108 as S108
from experiments import spike36 as S36

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike112_raw"
OUT = ROOT / "experiments" / "results" / "spike112.json"
N_BINS = 4


def run():
    RAW.mkdir(parents=True, exist_ok=True)
    TK, occ = S108.tasks(); Th = S36.ntk(S108.n, "tanh")
    nets = {k: S108.train(TK, act, M, 10_800 + i) for i, (k, (act, M)) in enumerate(S108.ARCHS.items())}
    pts = []
    for i, ((f, c), o) in enumerate(zip(TK, occ)):
        seen = np.array([(c >> x) & 1 for x in range(S108.K)], bool); held = ~seen
        kp = S36.kpred(Th, S108.n, f, c); pm = np.array(o["preds"], float).mean(0)
        occ_ans = np.where(pm > 0.5, True, np.where(pm < 0.5, False, kp))
        ids = {k: [i * S108.SEEDS + j for j in range(S108.SEEDS) if nets[k]["fit"][i * S108.SEEDS + j]] for k in S108.ARCHS}
        T8, R32 = ids["tanh8"], ids["relu32"]; pairs = []
        if len(T8) >= 2: pairs.append(("tanh8->tanh8", "tanh8", T8[0], "tanh8", T8[1]))
        if len(R32) >= 2: pairs.append(("relu32->relu32", "relu32", R32[0], "relu32", R32[1]))
        if T8 and R32:
            pairs += [("tanh8->relu32", "tanh8", T8[0], "relu32", R32[0]), ("relu32->tanh8", "relu32", R32[0], "tanh8", T8[0])]
        for name, ka, a, kb, b in pairs:
            na, nb = nets[ka], nets[kb]; da, db = na["out"][a], nb["out"][b]
            fmap = S108.procrustes(na["H"][a][seen], nb["H"][b][seen])
            y = S108.readout(nb, b, fmap(na["H"][a]))
            z_own = nb["H"][b] @ nb["W2"][b] + nb["b2"][b]          # recipient's own logit
            for x in np.where(held & (da != db))[0]:
                toward = float(z_own[x] * (1 if da[x] else -1))      # recipient's own margin toward the donor's answer (< 0)
                pts.append({"pair": name, "task": i, "occam": bool(da[x] == occ_ans[x]), "success": bool(y[x] == da[x]), "toward": toward})
    (RAW / "points.json").write_text(json.dumps(pts)); print("points", len(pts))


def analyse():
    P = json.loads((RAW / "points.json").read_text())
    t = np.array([p["toward"] for p in P]); oc = np.array([p["occam"] for p in P]); sc = np.array([p["success"] for p in P])
    edges = np.quantile(t, np.linspace(0, 1, N_BINS + 1)); b = np.clip(np.searchsorted(edges, t, side="right") - 1, 0, N_BINS - 1)
    strata = []; num = den = 0.0
    for k in range(N_BINS):
        s = b == k; n1, n0 = (s & oc).sum(), (s & ~oc).sum()
        if n1 and n0:
            d = sc[s & oc].mean() - sc[s & ~oc].mean(); w = n1 * n0 / (n1 + n0); num += w * d; den += w
            strata.append({"bin": k, "n_occam": int(n1), "n_non": int(n0), "diff": float(d), "toward_mean": float(t[s].mean())})
    adj = num / den if den else None
    raw = float(sc[oc].mean() - sc[~oc].mean())
    conf = float(np.median(t[oc]) - np.median(t[~oc]))
    from sklearn.linear_model import LogisticRegression
    lg = LogisticRegression(C=1e6, max_iter=1000).fit(np.column_stack([oc.astype(float), t]), sc)
    res = {"n_points": len(P), "raw_diff": raw, "stratified_diff": adj, "strata": strata,
           "median_margin_occam_minus_non": conf, "logit_coef_occam": float(lg.coef_[0][0]), "logit_coef_margin": float(lg.coef_[0][1]),
           "verdicts": {"H112.1": "NO VERDICT" if adj is None else "HELD" if adj >= 0.07 else "BROKEN" if adj <= 0 else "NEITHER"}}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
