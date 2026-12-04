"""Spike 118 (pre-registered in SPIKE_118_REPORT.md): is the stable history refinement (P237, P240) a recurrent-update
transient, and is it the same across GRU, LSTM and tanh-RNN?

  python -m experiments.spike118 run PART/K | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike109 as S109
from experiments import spike87 as S87

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike118_raw"
OUT = ROOT / "experiments" / "results" / "spike118.json"
REC = ROOT / "experiments" / "results" / "spike113_raw"
N_SEQ, T, BURN = 300, 30, 5


def build(cell, L):
    import torch
    nn = torch.nn
    class M(nn.Module):
        def __init__(s):
            super().__init__(); s.e = nn.Embedding(L, 16)
            s.r = nn.LSTM(16, 64, batch_first=True) if cell == "lstm" else nn.RNN(16, 64, nonlinearity="tanh", batch_first=True)
            s.h = nn.Linear(64, 1)
        def hidden(s, X):
            return s.r(s.e(X))[0]
        def forward(s, X):
            return s.h(s.hidden(X))
    return M()


def train(A, cell, seed, steps=6000):
    import torch
    nn = torch.nn; Dl, O = S109.automaton(A); L = Dl.shape[0]
    torch.manual_seed(seed); rng = np.random.default_rng(seed)
    mdl = build(cell, L); opt = torch.optim.Adam(mdl.parameters(), lr=0.003); sch = torch.optim.lr_scheduler.CosineAnnealingLR(opt, steps)
    def sample(B, Tn, r):
        X = r.integers(0, L, size=(B, Tn)); Y = np.zeros((B, Tn, 1), np.float32)
        for b in range(B):
            _, o = S109.roll(Dl, O, A["s0"], X[b]); Y[b, :, 0] = o
        return X, Y
    for _ in range(steps):
        X, Y = sample(64, 30, rng)
        loss = nn.functional.binary_cross_entropy_with_logits(mdl(torch.tensor(X)), torch.tensor(Y)); opt.zero_grad(); loss.backward(); opt.step(); sch.step()
    with torch.no_grad():
        X, Y = sample(500, 30, np.random.default_rng(seed + 10 ** 6))
        fit = float(((mdl(torch.tensor(X)) > 0).float() == torch.tensor(Y)).float().mean())
    return mdl, fit


def measures(A, models, rng):
    import torch
    Dl, O = S109.automaton(A); L = Dl.shape[0]
    X = rng.integers(0, L, size=(N_SEQ, T)); Q = np.zeros((N_SEQ, T), int)
    for b in range(N_SEQ):
        q = A["s0"]
        for t in range(T):
            q = Dl[X[b, t]][q]; Q[b, t] = q
    with torch.no_grad():
        H = {k: m.hidden(torch.tensor(X)).numpy()[:, BURN:].reshape(-1, 64) for k, m in models.items()}
    q = Q[:, BURN:].ravel()
    ctx = {kk: sum(X[:, BURN - j:T - j] * L ** j for j in range(kk)).ravel() for kk in (1, 2, 3)}
    def resid(Hm):
        R = Hm.copy()
        for s in np.unique(q):
            R[q == s] -= Hm[q == s].mean(0)
        return R
    def ctx_share(R, c):
        C = np.zeros_like(R)
        for s in np.unique(q):
            for v in np.unique(c[q == s]):
                m = (q == s) & (c == v); C[m] = R[m].mean(0)
        return float((C ** 2).sum() / max((R ** 2).sum(), 1e-12))
    out = {}
    Rs = {k: resid(v) for k, v in H.items()}
    for k, Hm in H.items():
        out[f"collapse_{k}"] = float((Rs[k] ** 2).sum() / ((Hm - Hm.mean(0)) ** 2).sum())
        for kk, c in ctx.items():
            out[f"ctx{kk}_{k}"] = ctx_share(Rs[k], c)
    for k in ("lstm", "rnn"):
        f = S109.procrustes(H[k], H["gru"]); Rm = resid(f(H[k]))
        out[f"shared_gru_{k}"] = float(1 - ((Rs["gru"] - Rm) ** 2).sum() / max((Rs["gru"] ** 2).sum(), 1e-12))
    return out


def run(part="0/1"):
    import torch
    from experiments.spike60 import build as b60
    torch.set_num_threads(1); RAW.mkdir(parents=True, exist_ok=True)
    P = json.load(open(S87.PRED)); k, K = map(int, part.split("/"))
    for j, A in enumerate(P["automata"]):
        if j % K != k:
            continue
        pth = RAW / f"{A['id']}.json"
        if pth.exists():
            continue
        Dl, _ = S109.automaton(A)
        gru = b60("gru", Dl.shape[0], 1); gru.load_state_dict(torch.load(REC / f"{A['id']}_gru_a.pt")); gru.eval()
        base = 11_800 + 10 * A["id"]
        lstm, fl = train(A, "lstm", base); rnn, fr = train(A, "rnn", base + 1)
        r = {"id": A["id"], "fit": {"gru": json.loads((REC / f"{A['id']}.json").read_text())["fit"]["gru_a"], "lstm": fl, "rnn": fr},
             **measures(A, {"gru": gru, "lstm": lstm, "rnn": rnn}, np.random.default_rng(11_850 + A["id"]))}
        pth.write_text(json.dumps(r)); print(json.dumps(r), flush=True)


def analyse():
    R = [json.loads(p.read_text()) for p in sorted(RAW.glob("*.json"))]
    res = {"n_automata": len(R), "fits": {a: float(np.mean([r["fit"][a] for r in R])) for a in ("gru", "lstm", "rnn")}}
    for a in ("gru", "lstm", "rnn"):
        ok = [r for r in R if r["fit"][a] >= 0.99]
        res[a] = {"n": len(ok), "median_collapse": float(np.median([r[f"collapse_{a}"] for r in ok])) if ok else None,
                  **{f"median_ctx{k}": float(np.median([r[f"ctx{k}_{a}"] for r in ok])) if ok else None for k in (1, 2, 3)}}
    sh = {}
    for a in ("lstm", "rnn"):
        ok = [r for r in R if r["fit"][a] >= 0.99 and r["fit"]["gru"] >= 0.99]
        sh[a] = float(np.median([r[f"shared_gru_{a}"] for r in ok])) if ok else None
    res["median_shared_with_gru"] = sh
    cols = [res[a]["median_collapse"] for a in ("gru", "lstm", "rnn") if res[a]["median_collapse"] is not None]
    v1 = "NO VERDICT" if len(cols) < 3 else "HELD" if min(cols) >= 0.15 else "BROKEN" if min(cols) <= 0.05 else "NEITHER"
    svals = [v for v in sh.values() if v is not None]
    v2 = "NO VERDICT" if len(svals) < 2 else "HELD" if min(svals) >= 0.4 else "BROKEN" if max(svals) <= 0.1 else "NEITHER"
    g1 = res["gru"]["median_ctx1"]
    v3 = "HELD" if g1 >= 0.5 else "BROKEN" if g1 <= 0.2 else "NEITHER"
    res["verdicts"] = {"H118.1": v1, "H118.2": v2, "H118.3": v3}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": lambda: run(sys.argv[2] if len(sys.argv) > 2 else "0/1"), "analyse": analyse}[sys.argv[1]]()
