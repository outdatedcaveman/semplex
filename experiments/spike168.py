"""Spike 168 (pre-registered in SPIKE_168_REPORT.md): probabilistic vs shortest-separation Nerode distance vs GRU geometry.

  python -m experiments.spike168 run | analyse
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
from experiments import spike87 as S87

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike168_raw"
OUT = ROOT / "experiments" / "results" / "spike168.json"
N_SEQ, T, BURN, H = 300, 30, 5, 10


def prob_nerode(Dl, O, H=H):
    m = Dl.shape[1]; L = Dl.shape[0]; Dm = np.zeros((m, m))
    for a in range(m):
        for b in range(m):
            P = np.zeros((m, m)); P[a, b] = 1.0; tot = 0.0
            for h in range(H + 1):
                tot += sum(P[p, q] for p in range(m) for q in range(m) if O[p] != O[q])
                Pn = np.zeros((m, m))
                for p in range(m):
                    for q in range(m):
                        if P[p, q]:
                            for x in range(L):
                                Pn[Dl[x][p], Dl[x][q]] += P[p, q] / L
                P = Pn
            Dm[a, b] = tot
    return Dm


def geometry(A, mdl, seed):
    import torch
    Dl, O = S109.automaton(A); L = Dl.shape[0]; O = np.array(O)
    rng = np.random.default_rng(seed); X = rng.integers(0, L, size=(N_SEQ, T)); Q = np.zeros((N_SEQ, T), int)
    for b in range(N_SEQ):
        q = A["s0"]
        for t in range(T):
            q = Dl[X[b, t]][q]; Q[b, t] = q
    with torch.no_grad():
        Hh = mdl.hidden(torch.tensor(X)).numpy()
    Hf = Hh[:, BURN:].reshape(-1, Hh.shape[-1]); Qf = Q[:, BURN:].ravel()
    return Hf, Qf, X, Dl, O


def run():
    import torch
    from experiments.spike60 import build
    torch.set_num_threads(2); RAW.mkdir(parents=True, exist_ok=True); rows = []
    for A in json.load(open(S87.PRED))["automata"]:
        Dl, O = S109.automaton(A); mdl = build("gru", Dl.shape[0], 1); mdl.load_state_dict(torch.load(S113.RAW / f"{A['id']}_gru_a.pt")); mdl.eval()
        Hf, Qf, _, Dl, O = geometry(A, mdl, 16_800 + A["id"]); states = np.unique(Qf)
        r = {"id": A["id"], "n_states": int(len(states))}
        if len(states) >= 4:
            k = S167.nerode(Dl, O); Dp = prob_nerode(Dl, O); mu = {q: Hf[Qf == q].mean(0) for q in states}
            pairs = [(a, b) for i, a in enumerate(states) for b in states[i + 1:]]
            cd = np.array([np.linalg.norm(mu[a] - mu[b]) for a, b in pairs]); kk = np.array([k[a, b] for a, b in pairs])
            cands = {"pow2": np.where(np.isinf(kk), 0, 2.0 ** (-kk)), "inv": np.where(np.isinf(kk), 0, 1 / (1 + kk)), "D10": np.array([Dp[a, b] for a, b in pairs])}
            for nm, v in cands.items():
                r[f"rho_{nm}"] = float(spearmanr(cd, v)[0]) if np.std(v) > 0 else None
            lv = sorted(set(kk[np.isfinite(kk)].tolist()))
            if len(lv) >= 2:
                means = [cd[kk == l].mean() for l in lv]; r["monotone"] = bool(all(means[i] > means[i + 1] for i in range(len(means) - 1))); r["levels"] = lv; r["level_means"] = [float(x) for x in means]
        rows.append(r); print(r, flush=True)
    (RAW / "rows.json").write_text(json.dumps(rows))


def analyse():
    R = [r for r in json.loads((RAW / "rows.json").read_text()) if r.get("rho_D10") is not None]
    comp = [r for r in R if r.get("rho_pow2") is not None]; wins = sum(r["rho_D10"] > r["rho_pow2"] for r in comp)
    mono = [r["monotone"] for r in R if "monotone" in r]
    res = {"n_eligible": len(R), "n_compared": len(comp), "D10_beats_pow2": wins,
           "median_rho": {nm: float(np.median([r[f"rho_{nm}"] for r in R if r.get(f"rho_{nm}") is not None])) for nm in ("pow2", "inv", "D10")},
           "n_mono_eligible": len(mono), "share_monotone": float(np.mean(mono)) if mono else None, "rows": R}
    f = wins / max(len(comp), 1)
    res["verdicts"] = {"H168.1": "HELD" if f >= 2 / 3 else "BROKEN" if f <= 1 / 3 else "NEITHER",
                       "H168.2": "NO VERDICT" if not mono else "HELD" if res["share_monotone"] >= 0.8 else "BROKEN" if res["share_monotone"] <= 0.5 else "NEITHER",
                       "H168.3": "HELD" if res["median_rho"]["D10"] >= 0.85 else "BROKEN" if res["median_rho"]["D10"] <= 0.6 else "NEITHER"}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps({k: v for k, v in res.items() if k != "rows"}, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
