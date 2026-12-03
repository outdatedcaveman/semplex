"""Spike 109 (pre-registered in SPIKE_109_REPORT.md): Plato's Key for belief states. Rotate a donor network's hidden
state after a prefix into a recipient GRU, let the recipient run on a fresh suffix, and ask whether it continues from
the donor's automaton state. Donors: GRU (other seed), GRU with MLP readout, causal transformer. Automata: Spike 87's 16.

  python -m experiments.spike109 run PART/K | analyse
"""
from __future__ import annotations

import json
import os
import pathlib
import sys

import numpy as np

from experiments import spike87 as S87

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike109_raw"
OUT = ROOT / "experiments" / "results" / "spike109.json"
MODELS = {"gru_a": ("gru", "lin", 0), "gru_b": ("gru", "lin", 1), "gru_mlp": ("gru", "mlp", 2), "tf": ("tf", "lin", 3)}
STEPS, PRE, SUF, N_FIT, N_TEST = 6000, 15, 10, 300, 400


def automaton(A):
    D = np.array(A["D"]); Dl = np.vstack([D, np.arange(D.shape[1])[None]]); return Dl, np.array(A["out"])


def roll(Dl, O, q, X):
    out = []
    for x in X:
        q = Dl[x][q]; out.append(O[q])
    return q, out


def train(A, arch, ro, seed):
    import torch
    from experiments.spike60 import build
    nn = torch.nn; Dl, O = automaton(A); L = Dl.shape[0]
    torch.manual_seed(seed); rng = np.random.default_rng(seed)
    mdl = build("gru" if arch == "gru" else "tf", L, 1)
    if ro == "mlp":
        mdl.h = nn.Sequential(nn.Linear(64, 64), nn.Tanh(), nn.Linear(64, 64), nn.Tanh(), nn.Linear(64, 1))
    def sample(B, T, r):
        X = r.integers(0, L, size=(B, T)); Y = np.zeros((B, T, 1), np.float32)
        for b in range(B):
            _, o = roll(Dl, O, A["s0"], X[b]); Y[b, :, 0] = o
        return X, Y
    opt = torch.optim.Adam(mdl.parameters(), lr=0.003); sch = torch.optim.lr_scheduler.CosineAnnealingLR(opt, STEPS)
    for _ in range(STEPS):
        X, Y = sample(64, 30, rng)
        loss = nn.functional.binary_cross_entropy_with_logits(mdl(torch.tensor(X)), torch.tensor(Y)); opt.zero_grad(); loss.backward(); opt.step(); sch.step()
    with torch.no_grad():
        X, Y = sample(500, 30, np.random.default_rng(seed + 10 ** 6))
        fit = float(((mdl(torch.tensor(X)) > 0).float() == torch.tensor(Y)).float().mean())
    return mdl, fit


def keys(mdl, X):
    import torch
    with torch.no_grad():
        return mdl.hidden(torch.tensor(X))[:, -1].numpy()


def run_suffix(gru, h, U):
    import torch
    with torch.no_grad():
        H = gru.hidden(torch.tensor(U), torch.tensor(h, dtype=torch.float32)[None])
        return (gru.h(H)[..., 0] > 0).numpy()


def procrustes(A, B):
    ma, mb = A.mean(0), B.mean(0); U, _, Vt = np.linalg.svd((A - ma).T @ (B - mb)); R = U @ Vt
    s = np.linalg.norm(B - mb) / max(np.linalg.norm(A - ma), 1e-12); return lambda X: (X - ma) @ R * s + mb


def ridge(A, B, lam=1e-2):
    ma, mb = A.mean(0), B.mean(0); W = np.linalg.solve((A - ma).T @ (A - ma) + lam * np.eye(A.shape[1]), (A - ma).T @ (B - mb))
    return lambda X: (X - ma) @ W + mb


def evaluate(A, models, rng):
    Dl, O = automaton(A); L, m = Dl.shape
    Xf = rng.integers(0, L, size=(N_FIT, PRE)); Xt = rng.integers(0, L, size=(N_TEST, PRE)); U = rng.integers(0, L, size=(N_TEST, SUF))
    qs = np.array([roll(Dl, O, A["s0"], x)[0] for x in Xt])
    # informative suffix positions: the output depends on the start state
    target = np.array([roll(Dl, O, q, u)[1] for q, u in zip(qs, U)], bool)
    allstates = np.array([[roll(Dl, O, s, u)[1] for s in range(m)] for u in U], bool)   # (N, m, SUF)
    info = ~(allstates.all(1) | (~allstates).all(1))
    rec = models["gru_a"]; Kr_f, Kr_t = keys(rec, Xf), keys(rec, Xt)
    acc = lambda pred: float((pred == target)[info].mean()) if info.any() else None
    res = {"n_info": int(info.sum()), "self": acc(run_suffix(rec, Kr_t, U))}
    for dn in ("gru_b", "gru_mlp", "tf"):
        Kd_f, Kd_t = keys(models[dn], Xf), keys(models[dn], Xt)
        f_rot, f_ridge = procrustes(Kd_f, Kr_f), ridge(Kd_f, Kr_f)
        f_shuf = procrustes(Kd_f, Kr_f[rng.permutation(N_FIT)])
        Q, _ = np.linalg.qr(rng.standard_normal((64, 64)))
        s = np.linalg.norm(Kr_f - Kr_f.mean(0)) / np.linalg.norm(Kd_f - Kd_f.mean(0))
        f_rand = lambda X: (X - Kd_f.mean(0)) @ Q * s + Kr_f.mean(0)
        res[dn] = {k: acc(run_suffix(rec, f(Kd_t), U)) for k, f in (("rot", f_rot), ("ridge", f_ridge), ("shuffled", f_shuf), ("random", f_rand))}
    return res


def run(part="0/1"):
    import torch
    torch.set_num_threads(1); RAW.mkdir(parents=True, exist_ok=True)
    P = json.load(open(S87.PRED)); k, K = map(int, part.split("/"))
    for j, A in enumerate(P["automata"]):
        if j % K != k:
            continue
        pth = RAW / f"{A['id']}.json"
        if pth.exists():
            continue
        models, fits = {}, {}
        for name, (arch, ro, off) in MODELS.items():
            models[name], fits[name] = train(A, arch, ro, 10_900 + 10 * A["id"] + off)
        r = {"id": A["id"], "m": len(A["pi"]), "fit": fits, "res": evaluate(A, models, np.random.default_rng(10_950 + A["id"]))}
        pth.write_text(json.dumps(r)); print(A["id"], json.dumps(r), flush=True)


def analyse():
    R = [json.loads(p.read_text()) for p in sorted(RAW.glob("*.json"))]
    def pool(dn, key):
        rows = [r for r in R if r["fit"]["gru_a"] >= 0.99 and r["fit"][dn] >= 0.99 and r["res"]["n_info"] > 0]
        tot = sum(r["res"]["n_info"] for r in rows)
        return (sum(r["res"][dn][key] * r["res"]["n_info"] for r in rows) / tot if tot else None), len(rows)
    ok_self = [r for r in R if r["fit"]["gru_a"] >= 0.99 and r["res"]["n_info"] > 0]
    self_acc = sum(r["res"]["self"] * r["res"]["n_info"] for r in ok_self) / max(sum(r["res"]["n_info"] for r in ok_self), 1)
    res = {"n_automata": len(R), "fits": {n: float(np.mean([r["fit"][n] for r in R])) for n in MODELS}, "self": self_acc, "donors": {}}
    for dn in ("gru_b", "gru_mlp", "tf"):
        res["donors"][dn] = {k: pool(dn, k)[0] for k in ("rot", "ridge", "shuffled", "random")}; res["donors"][dn]["n_automata"] = pool(dn, "rot")[1]
    D = res["donors"]
    def tri(v, hi, lo, n, need=6):
        return "NO VERDICT" if v is None or n < need else "HELD" if v >= hi else "BROKEN" if v <= lo else "NEITHER"
    g = D["gru_b"]; ctrl = max(g["shuffled"], g["random"])
    v1 = "NO VERDICT" if g["rot"] is None else "HELD" if g["rot"] >= 0.85 and g["rot"] >= 0.9 * self_acc and ctrl <= 0.7 else "BROKEN" if g["rot"] - ctrl <= 0.05 else "NEITHER"
    v2 = tri(D["gru_mlp"]["rot"], 0.8, 0.6, D["gru_mlp"]["n_automata"])
    v3 = tri(D["tf"]["rot"], 0.7, 0.55, D["tf"]["n_automata"])
    gaps = [d["ridge"] - d["rot"] for d in D.values() if d["rot"] is not None]
    v4 = "HELD" if gaps and max(gaps) <= 0.05 else "BROKEN" if gaps and max(gaps) >= 0.15 else "NEITHER"
    res["verdicts"] = {"H109.1": v1, "H109.2": v2, "H109.3": v3, "H109.4": v4}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": lambda: run(sys.argv[2] if len(sys.argv) > 2 else "0/1"), "analyse": analyse}[sys.argv[1]]()
