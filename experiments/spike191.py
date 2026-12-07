"""Spike 191 (pre-registered in SPIKE_191_REPORT.md): offset-randomised transformers; a stricter extraction certificate.

  python -m experiments.spike191 tf K/N | gru | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike109 as S109
from experiments import spike113 as S113
from experiments import spike180 as S180
from experiments import spike181 as S181
from experiments import spike184 as S184
from experiments import spike87 as S87

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike191_raw"
OUT = ROOT / "experiments" / "results" / "spike191.json"
STEPS, LAYERS, POS = 12_000, 3, 64


def build_tf(nL):
    import torch
    nn = torch.nn
    class T(nn.Module):
        def __init__(s):
            super().__init__(); s.e = nn.Embedding(nL, 64); s.p = nn.Embedding(POS, 64); s.off = 0
            layer = nn.TransformerEncoderLayer(64, 4, 256, dropout=0.0, batch_first=True, norm_first=True)
            s.t = nn.TransformerEncoder(layer, LAYERS, enable_nested_tensor=False); s.n = nn.LayerNorm(64); s.h = nn.Linear(64, 1)
        def hidden(s, X):
            Tn = X.shape[1]; mask = torch.triu(torch.full((Tn, Tn), float("-inf")), 1)
            return s.n(s.t(s.e(X) + s.p(torch.arange(Tn) + s.off)[None], mask=mask, is_causal=True))
        def forward(s, X):
            return s.h(s.hidden(X))
    return T()


def train_tf(A, seed):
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
        T = int(rng.integers(8, 31)); mdl.off = int(rng.integers(0, POS - T + 1))
        X, Y = sample(64, T, rng); loss = torch.nn.functional.binary_cross_entropy_with_logits(mdl(torch.tensor(X)), torch.tensor(Y))
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(mdl.parameters(), 1.0); opt.step(); sch.step()
    mdl.eval(); mdl.off = 0
    with torch.no_grad():
        X, Y = sample(500, 30, np.random.default_rng(seed + 10 ** 6)); fit = float(((mdl(torch.tensor(X)) > 0).float() == torch.tensor(Y)).float().mean())
        X, Y = sample(300, 60, np.random.default_rng(seed + 2 * 10 ** 6)); fit60 = float(((mdl(torch.tensor(X)) > 0).float() == torch.tensor(Y)).float().mean())
    return mdl, fit, fit60


def fidelity(mdl, machine, L, seed):
    import torch
    d, o, c0 = machine; X = np.random.default_rng(seed).integers(0, L, (300, 30)); Mo = np.zeros(X.shape, int)
    for b in range(300):
        c = c0
        for t in range(30):
            c = d[c][X[b, t]]; Mo[b, t] = o[c]
    with torch.no_grad():
        net = (mdl(torch.tensor(X))[..., 0].numpy() > 0).astype(int)
    return float(np.mean(net == Mo))


def tf(part="0/1"):
    import torch
    from sklearn.cluster import KMeans
    torch.set_num_threads(1); RAW.mkdir(parents=True, exist_ok=True); k0, K0 = map(int, part.split("/"))
    for j, A in enumerate(json.load(open(S87.PRED))["automata"]):
        f = RAW / f"tf_{A['id']}.json"
        if j % K0 != k0 or f.exists():
            continue
        Dl, O = S109.automaton(A); L = Dl.shape[0]; s0 = A["s0"]; mdl, fit, fit60 = train_tf(A, 19_100 + A["id"])
        X = np.random.default_rng(18_000 + A["id"]).integers(0, L, (400, 30)); Hs, y, succ, first = S184.points(mdl, X, L); H = Hs.reshape(-1, Hs.shape[-1]); M = {}
        for K in S184.KS:
            km = KMeans(K, n_init=4, random_state=18_000 + A["id"]).fit(H); M[K] = S184.build_machine(km, Hs, y, succ, first, K, L)
        r = {"arch": "tf", "id": A["id"], "fit": fit, "fit60": fit60, "exact": S180.equivalent(Dl, O, s0, *M[48]), "size": S180.moore_min(*M[48]),
             "stable": all(S181.mach_equiv(M[a], M[b], L) for a, b in ((32, 48), (48, 64), (32, 64))), "fidelity": fidelity(mdl, M[48], L, 19_150 + A["id"])}
        f.write_text(json.dumps(r)); print(r, flush=True)


def gru():
    import torch
    from sklearn.cluster import KMeans
    from experiments.spike60 import build
    torch.set_num_threads(1); RAW.mkdir(parents=True, exist_ok=True); rows = []
    for A in json.load(open(S87.PRED))["automata"]:
        Dl, O = S109.automaton(A); L = Dl.shape[0]; s0 = A["s0"]
        for tag in ("gru_a", "gru_b"):
            mdl = build("gru", L, 1); mdl.load_state_dict(torch.load(S113.RAW / f"{A['id']}_{tag}.pt")); mdl.eval()
            X = np.random.default_rng(18_000 + A["id"]).integers(0, L, (S180.N_SEQ, S180.T))
            with torch.no_grad():
                Hh = mdl.hidden(torch.tensor(X)); H = np.vstack([np.zeros((1, Hh.shape[-1])), Hh.reshape(-1, Hh.shape[-1]).numpy()]).astype(np.float32)
                yhat = (mdl.h(torch.tensor(H))[:, 0].numpy() > 0).astype(float)
                Fx = [mdl.hidden(torch.full((len(H), 1), x, dtype=torch.long), torch.tensor(H)[None])[:, 0].numpy().astype(np.float32) for x in range(L)]
            M = {}
            for K in S184.KS:
                km = KMeans(K, n_init=4, random_state=18_000 + A["id"]).fit(H); M[K] = S180.machine(km.labels_, [km.predict(F) for F in Fx], yhat, K, L, int(km.labels_[0]))
            r = {"arch": "gru", "id": A["id"], "model": tag, "exact": S180.equivalent(Dl, O, s0, *M[48]),
                 "stable": all(S181.mach_equiv(M[a], M[b], L) for a, b in ((32, 48), (48, 64), (32, 64))), "fidelity": fidelity(mdl, M[48], L, 19_150 + A["id"])}
            rows.append(r); print(r, flush=True)
    (RAW / "gru.json").write_text(json.dumps(rows))


def analyse():
    T = [json.loads(p.read_text()) for p in sorted(RAW.glob("tf_*.json"))]; G = json.loads((RAW / "gru.json").read_text())
    TG = [r for r in T if r["fit"] >= 0.95]; nR = sum(r["exact"] for r in TG); frac = nR / len(TG) if TG else None
    cert = lambda r: r["stable"] and r["fidelity"] >= 0.99
    C = [r for r in G + TG if cert(r)]; prec = float(np.mean([r["exact"] for r in C])) if C else None
    old = [r for r in G + TG if r["stable"]]; prec_old = float(np.mean([r["exact"] for r in old])) if old else None
    v = {"H191.1": "NO VERDICT" if len(TG) < 8 else "HELD" if frac >= 0.75 else "BROKEN" if frac <= 0.40 else "NEITHER",
         "H191.2": "NO VERDICT" if len(C) < 10 else "HELD" if prec >= 0.95 else "BROKEN" if prec < 0.80 else "NEITHER"}
    res = {"n_tf": len(T), "n_tf_guarded": len(TG), "tf_exact": nR, "tf_mean_fit": float(np.mean([r["fit"] for r in T])), "tf_mean_fit60": float(np.mean([r["fit60"] for r in T])),
           "tf_sizes": [r["size"] for r in TG], "n_certified": len(C), "precision_strict": prec, "recall_strict": float(np.mean([cert(r) for r in G + TG if r["exact"]])) if any(r["exact"] for r in G + TG) else None,
           "n_stable_old": len(old), "precision_old": prec_old, "verdicts": v, "tf": T, "gru": G}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps({k: x for k, x in res.items() if k not in ("tf", "gru")}, indent=1))


if __name__ == "__main__":
    {"tf": lambda: tf(sys.argv[2] if len(sys.argv) > 2 else "0/1"), "gru": gru, "analyse": analyse}[sys.argv[1]]()
