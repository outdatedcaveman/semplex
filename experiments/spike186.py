"""Spike 186 (pre-registered in SPIKE_186_REPORT.md): certified extraction from transformers trained to fit.

  python -m experiments.spike186 run K/N | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike109 as S109
from experiments import spike180 as S180
from experiments import spike181 as S181
from experiments import spike184 as S184
from experiments import spike87 as S87

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike186_raw"
OUT = ROOT / "experiments" / "results" / "spike186.json"
STEPS, LAYERS, LEN = 12_000, 3, 30


def build_tf(nL):
    import torch
    nn = torch.nn
    class T(nn.Module):
        def __init__(s):
            super().__init__(); s.e = nn.Embedding(nL, 64); s.p = nn.Embedding(LEN, 64)
            layer = nn.TransformerEncoderLayer(64, 4, 256, dropout=0.0, batch_first=True, norm_first=True)
            s.t = nn.TransformerEncoder(layer, LAYERS, enable_nested_tensor=False); s.n = nn.LayerNorm(64); s.h = nn.Linear(64, 1)
        def hidden(s, X):
            Tn = X.shape[1]; mask = torch.triu(torch.full((Tn, Tn), float("-inf")), 1)
            return s.n(s.t(s.e(X) + s.p(torch.arange(Tn))[None], mask=mask, is_causal=True))
        def forward(s, X):
            return s.h(s.hidden(X))
    return T()


def train(A, seed):
    import torch
    Dl, O = S109.automaton(A); L = Dl.shape[0]; torch.manual_seed(seed); rng = np.random.default_rng(seed); mdl = build_tf(L)
    def sample(B, T, r):
        X = r.integers(0, L, (B, T)); Y = np.zeros((B, T, 1), np.float32)
        for b in range(B):
            Y[b, :, 0] = S109.roll(Dl, O, A["s0"], X[b])[1]
        return X, Y
    opt = torch.optim.AdamW(mdl.parameters(), lr=1e-3, weight_decay=0.01)
    sch = torch.optim.lr_scheduler.LambdaLR(opt, lambda s: min(1.0, (s + 1) / 500) * 0.5 * (1 + np.cos(np.pi * s / STEPS)))
    for s in range(STEPS):
        T = int(min(LEN, 8 + (LEN - 8) * s / (0.5 * STEPS)))  # curriculum: length 8 -> 30 over the first half
        X, Y = sample(64, T, rng); loss = torch.nn.functional.binary_cross_entropy_with_logits(mdl(torch.tensor(X)), torch.tensor(Y))
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(mdl.parameters(), 1.0); opt.step(); sch.step()
    mdl.eval()
    with torch.no_grad():
        X, Y = sample(500, LEN, np.random.default_rng(seed + 10 ** 6)); fit = float(((mdl(torch.tensor(X)) > 0).float() == torch.tensor(Y)).float().mean())
    return mdl, fit


def run(part="0/1"):
    import torch
    from sklearn.cluster import KMeans
    from sklearn.metrics import silhouette_score
    torch.set_num_threads(1); RAW.mkdir(parents=True, exist_ok=True); k0, K0 = map(int, part.split("/"))
    for j, A in enumerate(json.load(open(S87.PRED))["automata"]):
        f = RAW / f"{A['id']}.json"
        if j % K0 != k0 or f.exists():
            continue
        Dl, O = S109.automaton(A); L = Dl.shape[0]; s0 = A["s0"]; mdl, fit = train(A, 18_600 + A["id"])
        X = np.random.default_rng(18_000 + A["id"]).integers(0, L, (400, 30)); Hs, y, succ, first = S184.points(mdl, X, L); H = Hs.reshape(-1, Hs.shape[-1])
        r = {"id": A["id"], "fit": fit}; M = {}
        for K in S184.KS:
            km = KMeans(K, n_init=4, random_state=18_000 + A["id"]).fit(H); M[K] = S184.build_machine(km, Hs, y, succ, first, K, L)
        r["R_exact"] = S180.equivalent(Dl, O, s0, *M[48]); r["R_size"] = S180.moore_min(*M[48])
        r["stable"] = all(S181.mach_equiv(M[a], M[b], L) for a, b in ((32, 48), (48, 64), (32, 64)))
        sub = np.random.default_rng(1).choice(len(H), 3000, replace=False); best = (-2, None)
        for k in range(2, 13):
            km = KMeans(k, n_init=4, random_state=18_000 + A["id"]).fit(H); sc = silhouette_score(H[sub], km.labels_[sub])
            if sc > best[0]:
                best = (sc, km)
        r["B_k"] = int(best[1].n_clusters); r["B_exact"] = S180.equivalent(Dl, O, s0, *S184.build_machine(best[1], Hs, y, succ, first, r["B_k"], L))
        f.write_text(json.dumps(r)); print(r, flush=True)


def analyse():
    R = [json.loads(p.read_text()) for p in sorted(RAW.glob("*.json"))]; G = [r for r in R if r["fit"] >= 0.95]
    nR = sum(r["R_exact"] for r in G); nB = sum(r["B_exact"] for r in G); st = [r for r in G if r["stable"]]
    prec = float(np.mean([r["R_exact"] for r in st])) if st else None; frac = nR / len(G) if G else None
    if len(G) < 8:
        v = {"H186.1": "NO VERDICT", "H186.2": "NO VERDICT", "H186.3": "NO VERDICT"}
    else:
        v = {"H186.1": "HELD" if frac >= 0.75 else "BROKEN" if frac <= 0.40 else "NEITHER",
             "H186.2": "HELD" if nR - nB >= 4 else "BROKEN" if nR - nB <= 0 else "NEITHER",
             "H186.3": "NO VERDICT" if len(st) < 6 else "HELD" if prec >= 0.90 else "BROKEN" if prec < 0.70 else "NEITHER"}
    res = {"n": len(R), "n_guarded": len(G), "mean_fit": float(np.mean([r["fit"] for r in R])), "R_exact": nR, "B_exact": nB, "n_stable": len(st),
           "precision_stable": prec, "verdicts": v, "rows": R}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps({k: x for k, x in res.items() if k != "rows"}, indent=1))


if __name__ == "__main__":
    {"run": lambda: run(sys.argv[2] if len(sys.argv) > 2 else "0/1"), "analyse": analyse}[sys.argv[1]]()
