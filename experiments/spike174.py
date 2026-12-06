"""Spike 174 (pre-registered in SPIKE_174_REPORT.md): empirical test of the graded Nerode lower bound on GRUs.

  python -m experiments.spike174 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np
from scipy.stats import spearmanr

from experiments import spike109 as S109
from experiments import spike113 as S113
from experiments import spike167 as S167
from experiments import spike168 as S168
from experiments import spike87 as S87

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike174_raw"
OUT = ROOT / "experiments" / "results" / "spike174.json"


def run():
    import torch
    from experiments.spike60 import build
    torch.set_num_threads(2); RAW.mkdir(parents=True, exist_ok=True); rows = []
    for A in json.load(open(S87.PRED))["automata"]:
        Dl, O = S109.automaton(A); L_ = Dl.shape[0]
        mdl = build("gru", L_, 1); mdl.load_state_dict(torch.load(S113.RAW / f"{A['id']}_gru_a.pt")); mdl.eval()
        Hf, Qf, X, Dl, O = S168.geometry(A, mdl, 16_800 + A["id"]); rng = np.random.default_rng(17_400 + A["id"])
        W = mdl.h.weight.detach().numpy(); b = float(mdl.h.bias.detach().numpy()[0])
        L = float(np.linalg.norm(W, 2)); logit = Hf @ W[0] + b; m = float(np.percentile(np.abs(logit), 5))
        I = rng.integers(0, len(Hf), 2000); J = rng.integers(0, len(Hf), 2000); ratios = []
        with torch.no_grad():
            for x in range(L_):
                xa = torch.full((2000, 1), x, dtype=torch.long)
                Fa = mdl.hidden(xa, torch.tensor(Hf[I], dtype=torch.float32)[None])[:, 0].numpy()
                Fb = mdl.hidden(xa, torch.tensor(Hf[J], dtype=torch.float32)[None])[:, 0].numpy()
                d0 = np.linalg.norm(Hf[I] - Hf[J], axis=1); d1 = np.linalg.norm(Fa - Fb, axis=1); ok = d0 > 1e-6
                ratios.append(d1[ok] / d0[ok])
        Lam = float(np.percentile(np.concatenate(ratios), 95))
        k = S167.nerode(Dl, O); P = rng.integers(0, len(Hf), (5000, 2)); kk = k[Qf[P[:, 0]], Qf[P[:, 1]]]
        sel = (Qf[P[:, 0]] != Qf[P[:, 1]]) & np.isfinite(kk); P, kk = P[sel], kk[sel]
        d = np.linalg.norm(Hf[P[:, 0]] - Hf[P[:, 1]], axis=1); B = 2 * m / (L * Lam ** kk)
        r = {"id": A["id"], "L": L, "m": m, "Lambda": Lam, "valid": float(np.mean(d >= B)), "tight": float(np.median(d / B))}
        lv = sorted(set(kk.tolist()))
        if len(lv) >= 2:
            md = [d[kk == l].mean() for l in lv]; slope = np.polyfit(lv, np.log(md), 1)[0]; r["decay_base"] = float(np.exp(-slope)); r["levels"] = lv
        rows.append(r); print(r, flush=True)
    (RAW / "rows.json").write_text(json.dumps(rows))


def analyse():
    R = json.loads((RAW / "rows.json").read_text()); D = [r for r in R if "decay_base" in r]
    rho = float(spearmanr([np.log(r["decay_base"]) for r in D], [np.log(r["Lambda"]) for r in D])[0]) if len(D) >= 4 else None
    res = {"n": len(R), "median_valid": float(np.median([r["valid"] for r in R])), "median_tight": float(np.median([r["tight"] for r in R])),
           "median_Lambda": float(np.median([r["Lambda"] for r in R])), "n_decay": len(D),
           "median_decay_base": float(np.median([r["decay_base"] for r in D])) if D else None, "rho_logb_logLambda": rho, "rows": R}
    v = {"H174.1": "HELD" if res["median_valid"] >= 0.95 else "BROKEN" if res["median_valid"] <= 0.8 else "NEITHER",
         "H174.2": "HELD" if res["median_tight"] <= 3 else "BROKEN" if res["median_tight"] >= 10 else "NEITHER",
         "H174.3": "NO VERDICT" if rho is None else "HELD" if rho >= 0.5 else "BROKEN" if rho <= 0 else "NEITHER"}
    res["verdicts"] = v
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps({k: x for k, x in res.items() if k != "rows"}, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
