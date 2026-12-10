"""Spike 216 (pre-registered in SPIKE_216_REPORT.md): transformers without positional embeddings (NoPE).

  python -m experiments.spike216 run K/N | analyse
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
from experiments import spike186 as S186
from experiments import spike212 as S212
from experiments import spike87 as S87

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike216_raw"
OUT = ROOT / "experiments" / "results" / "spike216.json"
STEPS, LAYERS, LEN = S186.STEPS, S186.LAYERS, S186.LEN


def build_nope(nL):
    import torch
    nn = torch.nn

    class T(nn.Module):
        def __init__(s):
            super().__init__(); s.e = nn.Embedding(nL, 64)
            layer = nn.TransformerEncoderLayer(64, 4, 256, dropout=0.0, batch_first=True, norm_first=True)
            s.t = nn.TransformerEncoder(layer, LAYERS, enable_nested_tensor=False); s.n = nn.LayerNorm(64); s.h = nn.Linear(64, 1)

        def hidden(s, X):
            Tn = X.shape[1]; mask = torch.triu(torch.full((Tn, Tn), float("-inf")), 1)
            return s.n(s.t(s.e(X), mask=mask, is_causal=True))

        def forward(s, X):
            return s.h(s.hidden(X))
    return T()


def train(A, seed):
    import torch
    Dl, O = S109.automaton(A); L = Dl.shape[0]; torch.manual_seed(seed); rng = np.random.default_rng(seed); mdl = build_nope(L)

    def sample(B, T, r):
        X = r.integers(0, L, (B, T)); Y = np.zeros((B, T, 1), np.float32)
        for b in range(B):
            Y[b, :, 0] = S109.roll(Dl, O, A["s0"], X[b])[1]
        return X, Y
    opt = torch.optim.AdamW(mdl.parameters(), lr=1e-3, weight_decay=0.01)
    sch = torch.optim.lr_scheduler.LambdaLR(opt, lambda s: min(1.0, (s + 1) / 500) * 0.5 * (1 + np.cos(np.pi * s / STEPS)))
    for s in range(STEPS):
        T = int(min(LEN, 8 + (LEN - 8) * s / (0.5 * STEPS)))
        X, Y = sample(64, T, rng); loss = torch.nn.functional.binary_cross_entropy_with_logits(mdl(torch.tensor(X)), torch.tensor(Y))
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(mdl.parameters(), 1.0); opt.step(); sch.step()
    mdl.eval()
    with torch.no_grad():
        X, Y = sample(500, LEN, np.random.default_rng(seed + 10 ** 6)); fit = float(((mdl(torch.tensor(X)) > 0).float() == torch.tensor(Y)).float().mean())
    return mdl, fit


def run(part="0/1"):
    import torch
    from sklearn.cluster import KMeans
    torch.set_num_threads(1); RAW.mkdir(parents=True, exist_ok=True); k0, K0 = map(int, part.split("/"))
    for j, A in enumerate(json.load(open(S87.PRED))["automata"]):
        f = RAW / f"{A['id']}.json"
        if j % K0 != k0 or f.exists():
            continue
        Dl, O = S109.automaton(A); L = Dl.shape[0]; s0 = A["s0"]; mdl, fit = train(A, 21_600 + A["id"])
        X = np.random.default_rng(18_000 + A["id"]).integers(0, L, (400, 30)); Hs, y, succ, first = S184.points(mdl, X, L)
        H = Hs.reshape(-1, Hs.shape[-1]); r = {"id": A["id"], "fit": fit}; M = {}; KM = {}
        for K in S184.KS:
            km = KMeans(K, n_init=4, random_state=18_000 + A["id"]).fit(H); KM[K] = km; M[K] = S184.build_machine(km, Hs, y, succ, first, K, L)
        r["R_exact"] = bool(S180.equivalent(Dl, O, s0, *M[48])); r["R_size"] = S180.moore_min(*M[48])
        r["stable"] = bool(all(S181.mach_equiv(M[a], M[b], L) for a, b in ((32, 48), (48, 64), (32, 64))))
        part_ = S212.moore_partition(*M[48], L); lab = KM[48].predict(H); plab = np.array([part_.get(int(c), -1) for c in lab])
        G = np.random.default_rng(21_200).standard_normal((2000, H.shape[1])); W = {}; MU = {}
        for c in set(part_.values()):
            P = H[plab == c]
            if len(P) >= 2:
                W[c] = S212.mean_width(P, G); MU[c] = P.mean(0)
        rat = [float(np.linalg.norm(MU[a] - MU[b]) / (W[a] + W[b] + 1e-12)) for a in W for b in W if a < b]
        r["index"] = min(rat) if rat else None
        f.write_text(json.dumps(r)); print(r, flush=True)


def analyse():
    from sklearn.metrics import roc_auc_score
    R = [json.loads(p.read_text()) for p in sorted(RAW.glob("*.json"))]; G = [r for r in R if r["fit"] >= 0.95]
    nE = sum(r["R_exact"] for r in G); St = [r for r in G if r["stable"]]
    prec = (sum(r["R_exact"] for r in St) / len(St)) if St else None
    Gi = [r for r in G if r["index"] is not None]; ex = [r for r in Gi if r["R_exact"]]; nx = [r for r in Gi if not r["R_exact"]]
    auc = float(roc_auc_score([int(r["R_exact"]) for r in Gi], [r["index"] for r in Gi])) if len(ex) >= 2 and len(nx) >= 2 else None
    res = {"n": len(R), "n_guarded": len(G), "mean_fit": float(np.mean([r["fit"] for r in R])), "R_exact": int(nE),
           "n_stable": len(St), "precision_stable": prec, "auc_index": auc, "rows": R}
    if len(G) < 5:
        v = {h: "NO VERDICT" for h in ("H216.1", "H216.2", "H216.3")}
    else:
        v = {"H216.1": "HELD" if nE >= 3 else ("BROKEN" if nE == 0 else "NEITHER"),
             "H216.2": "NO VERDICT" if len(St) < 3 else ("HELD" if prec >= 0.8 else ("BROKEN" if prec < 0.5 else "NEITHER")),
             "H216.3": "NO VERDICT" if auc is None else ("HELD" if auc >= 0.8 else ("BROKEN" if auc <= 0.6 else "NEITHER"))}
    res["verdicts"] = v; OUT.write_text(json.dumps(res, indent=1)); print(json.dumps({k: x for k, x in res.items() if k != "rows"}, indent=1))


if __name__ == "__main__":
    {"run": lambda: run(*sys.argv[2:]), "analyse": analyse}[sys.argv[1]]()
