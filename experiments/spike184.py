"""Spike 184 (pre-registered in SPIKE_184_REPORT.md): certified automaton extraction from transformers.

  python -m experiments.spike184 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike109 as S109
from experiments import spike180 as S180
from experiments import spike181 as S181
from experiments import spike87 as S87

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike184_raw"
OUT = ROOT / "experiments" / "results" / "spike184.json"
KS = (32, 48, 64)


def points(mdl, X, L):
    import torch
    with torch.no_grad():
        Hs = mdl.hidden(torch.tensor(X)).numpy(); y = (mdl(torch.tensor(X))[..., 0].numpy() > 0)
        N, T = X.shape; succ = np.zeros((L, N, T - 1, Hs.shape[-1]), np.float32); first = np.zeros((L, N, Hs.shape[-1]), np.float32)
        for x in range(L):
            for t in range(T - 1):
                X2 = X.copy(); X2[:, t + 1] = x; succ[x, :, t] = mdl.hidden(torch.tensor(X2[:, :t + 2]))[:, t + 1].numpy()
            X2 = X.copy(); X2[:, 0] = x; first[x] = mdl.hidden(torch.tensor(X2[:, :1]))[:, 0].numpy()
    return Hs.astype(np.float32), y.astype(float), succ, first


def build_machine(km, Hs, y, succ, first, K, L):
    N, T, d = Hs.shape; lab = km.predict(Hs.reshape(-1, d)).reshape(N, T); out = {}; delta = {}
    nl = [km.predict(succ[x].reshape(-1, d)).reshape(N, T - 1) for x in range(L)]
    for c in range(K):
        m_all = lab == c; m_src = m_all[:, :T - 1]
        out[c] = int(round(y[m_all].mean())) if m_all.any() else 0
        delta[c] = [int(np.bincount(nl[x][m_src], minlength=K).argmax()) if m_src.any() else c for x in range(L)]
    s = K; out[s] = 0; delta[s] = [int(np.bincount(km.predict(first[x]), minlength=K).argmax()) for x in range(L)]
    return delta, out, s


def run():
    import torch
    from sklearn.cluster import KMeans
    from sklearn.metrics import silhouette_score
    torch.set_num_threads(2); RAW.mkdir(parents=True, exist_ok=True)
    rows = json.loads((RAW / "rows.json").read_text()) if (RAW / "rows.json").exists() else []; done = {r["id"] for r in rows}
    for A in json.load(open(S87.PRED))["automata"]:
        if A["id"] in done:
            continue
        Dl, O = S109.automaton(A); L = Dl.shape[0]; s0 = A["s0"]
        mdl, fit = S109.train(A, "tf", "lin", 18_400 + A["id"]); mdl.eval()
        X = np.random.default_rng(18_000 + A["id"]).integers(0, L, (400, 30))
        Hs, y, succ, first = points(mdl, X, L); H = Hs.reshape(-1, Hs.shape[-1])
        r = {"id": A["id"], "fit": fit}; M = {}
        for K in KS:
            km = KMeans(K, n_init=4, random_state=18_000 + A["id"]).fit(H); M[K] = build_machine(km, Hs, y, succ, first, K, L)
        r["R_exact"] = S180.equivalent(Dl, O, s0, *M[48]); r["R_size"] = S180.moore_min(*M[48])
        r["stable"] = all(S181.mach_equiv(M[a], M[b], L) for a, b in ((32, 48), (48, 64), (32, 64)))
        sub = np.random.default_rng(1).choice(len(H), 3000, replace=False); best = (-2, None)
        for k in range(2, 13):
            km = KMeans(k, n_init=4, random_state=18_000 + A["id"]).fit(H); sc = silhouette_score(H[sub], km.labels_[sub])
            if sc > best[0]:
                best = (sc, km)
        r["B_k"] = int(best[1].n_clusters); r["B_exact"] = S180.equivalent(Dl, O, s0, *build_machine(best[1], Hs, y, succ, first, r["B_k"], L))
        rows.append(r); print(r, flush=True); (RAW / "rows.json").write_text(json.dumps(rows))


def analyse():
    R = json.loads((RAW / "rows.json").read_text()); G = [r for r in R if r["fit"] >= 0.95]
    nR = sum(r["R_exact"] for r in G); nB = sum(r["B_exact"] for r in G); st = [r for r in G if r["stable"]]
    prec = float(np.mean([r["R_exact"] for r in st])) if st else None; frac = nR / len(G) if G else None
    if len(G) < 8:
        v = {"H184.1": "NO VERDICT", "H184.2": "NO VERDICT", "H184.3": "NO VERDICT"}
    else:
        v = {"H184.1": "HELD" if frac >= 0.75 else "BROKEN" if frac <= 0.40 else "NEITHER",
             "H184.2": "HELD" if nR - nB >= 4 else "BROKEN" if nR - nB <= 0 else "NEITHER",
             "H184.3": "HELD" if len(st) >= 6 and prec >= 0.90 else "BROKEN" if prec is not None and prec < 0.70 else "NEITHER"}
    res = {"n": len(R), "n_guarded": len(G), "R_exact": nR, "B_exact": nB, "n_stable": len(st), "precision_stable": prec, "verdicts": v, "rows": R}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps({k: x for k, x in res.items() if k != "rows"}, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
