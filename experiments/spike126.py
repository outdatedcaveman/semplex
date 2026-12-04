"""Spike 126 (pre-registered in SPIKE_126_REPORT.md): deriving the history refinement. Do recurrent nets encode the
automaton's *edge* (previous state, last letter) rather than its node, and does the GRU's own linearised update
reproduce the within-state residual?

  python -m experiments.spike126 run PART/K | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike109 as S109
from experiments import spike118 as S118
from experiments import spike87 as S87

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike126_raw"
OUT = ROOT / "experiments" / "results" / "spike126.json"
REC = ROOT / "experiments" / "results" / "spike113_raw"
N_SEQ, T, BURN = 300, 30, 5


def sequences(A, rng):
    Dl, O = S109.automaton(A); L = Dl.shape[0]
    X = rng.integers(0, L, size=(N_SEQ, T)); Q = np.zeros((N_SEQ, T), int)
    for b in range(N_SEQ):
        q = A["s0"]
        for t in range(T):
            q = Dl[X[b, t]][q]; Q[b, t] = q
    return X, Q


def group_share(R, keys):
    C = np.zeros_like(R); u = {}
    for i, k in enumerate(keys):
        u.setdefault(k, []).append(i)
    for idx in u.values():
        C[idx] = R[idx].mean(0)
    return float((C ** 2).sum() / max((R ** 2).sum(), 1e-12))


def residual(H, q):
    R = H.copy()
    for s in np.unique(q):
        R[q == s] -= H[q == s].mean(0)
    return R


def gru_linearised_r2(gru, X, Q, H):
    """Predict h_t from the GRU update applied to (state centroid of q_{t-1} + residual_{t-1}), linearised at the
    centroid: r_t ~ F(mu_{q_{t-1}}, x_t) - mu_{q_t} + J_{q_{t-1},x_t} r_{t-1}. R^2 of the predicted within-state residual."""
    import torch
    cell = torch.nn.GRUCell(16, 64); cell.weight_ih.data = gru.r.weight_ih_l0.data; cell.weight_hh.data = gru.r.weight_hh_l0.data
    cell.bias_ih.data = gru.r.bias_ih_l0.data; cell.bias_hh.data = gru.r.bias_hh_l0.data
    Hs = H.reshape(N_SEQ, T, 64); q = Q.ravel(); mu = {s: H.reshape(-1, 64)[q == s].mean(0) for s in np.unique(q)}
    cache = {}
    def lin(s, x):
        if (s, x) not in cache:
            m = torch.tensor(mu[s], dtype=torch.float32, requires_grad=True); e = gru.e(torch.tensor([x]))[0]
            f = cell(e[None], m[None])[0]; J = torch.autograd.functional.jacobian(lambda hh: cell(e[None].detach(), hh[None])[0], m.detach())
            cache[(s, x)] = (f.detach().numpy(), J.numpy())
        return cache[(s, x)]
    num = den = 0.0
    for b in range(N_SEQ):
        for t in range(BURN, T):
            s0, s1, x = Q[b, t - 1], Q[b, t], X[b, t]
            f, J = lin(s0, x); r_prev = Hs[b, t - 1] - mu[s0]
            pred = f - mu[s1] + J @ r_prev; act = Hs[b, t] - mu[s1]
            num += ((act - pred) ** 2).sum(); den += (act ** 2).sum()
    return float(1 - num / max(den, 1e-12))


def run(part="0/1"):
    import torch
    from experiments.spike60 import build
    torch.set_num_threads(1); RAW.mkdir(parents=True, exist_ok=True)
    P = json.load(open(S87.PRED)); k, K = map(int, part.split("/"))
    for j, A in enumerate(P["automata"]):
        if j % K != k:
            continue
        pth = RAW / f"{A['id']}.json"
        if pth.exists():
            continue
        Dl, _ = S109.automaton(A)
        gru = build("gru", Dl.shape[0], 1); gru.load_state_dict(torch.load(REC / f"{A['id']}_gru_a.pt")); gru.eval()
        base = 11_800 + 10 * A["id"]
        lstm, fl = S118.train(A, "lstm", base); rnn, fr = S118.train(A, "rnn", base + 1)          # identical to Spike 118
        X, Q = sequences(A, np.random.default_rng(12_600 + A["id"]))
        r = {"id": A["id"], "fit": {"lstm": fl, "rnn": fr}}
        with torch.no_grad():
            Hfull = {nm: m.hidden(torch.tensor(X)).numpy() for nm, m in (("gru", gru), ("lstm", lstm), ("rnn", rnn))}
        q = Q[:, BURN:].ravel(); qprev = Q[:, BURN - 1:T - 1].ravel(); x1 = X[:, BURN:].ravel()
        for nm, Hf in Hfull.items():
            Rr = residual(Hf[:, BURN:].reshape(-1, 64), q)
            r[f"letter_share_{nm}"] = group_share(Rr, list(zip(q, x1)))
            r[f"edge_share_{nm}"] = group_share(Rr, list(zip(q, qprev, x1)))
        with torch.no_grad():
            pass
        r["gru_linearised_r2"] = gru_linearised_r2(gru, X, Q, Hfull["gru"].reshape(-1, 64))
        pth.write_text(json.dumps(r)); print(json.dumps(r), flush=True)


def analyse():
    R = [json.loads(p.read_text()) for p in sorted(RAW.glob("*.json"))]
    med = lambda k, rs=R: float(np.median([r[k] for r in rs]))
    res = {"n_automata": len(R)}
    for nm in ("gru", "lstm", "rnn"):
        rs = R if nm == "gru" else [r for r in R if r["fit"][nm] >= 0.99]
        res[nm] = {"n": len(rs), "median_letter_share": med(f"letter_share_{nm}", rs), "median_edge_share": med(f"edge_share_{nm}", rs)}
    res["median_gru_linearised_r2"] = med("gru_linearised_r2")
    e_g, e_l, e_r = res["gru"]["median_edge_share"], res["lstm"]["median_edge_share"], res["rnn"]["median_edge_share"]
    tri = lambda v, hi, lo: "HELD" if v >= hi else "BROKEN" if v <= lo else "NEITHER"
    res["verdicts"] = {"H126.1": tri(min(e_g, e_l), 0.8, 0.6), "H126.2": tri(res["median_gru_linearised_r2"], 0.7, 0.3),
                       "H126.3": tri(min(e_g, e_l) - e_r, 0.1, 0.0)}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": lambda: run(sys.argv[2] if len(sys.argv) > 2 else "0/1"), "analyse": analyse}[sys.argv[1]]()
