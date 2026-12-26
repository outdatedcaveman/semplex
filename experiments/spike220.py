"""Spike 220 (pre-registered in SPIKE_220_REPORT.md): recall objective and geometry inheritance.

  python -m experiments.spike220 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike219 as S219

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike220_raw"
OUT = ROOT / "experiments" / "results" / "spike220.json"
NS, SEEDS, STEPS, ARMS = S219.NS, S219.SEEDS, S219.STEPS, S219.ARMS


def data(mode, perm):
    X, _ = S219.data(mode, perm); T = np.zeros_like(X); inv = np.argsort(perm)
    for s in range(NS):
        T[s] = X[NS + perm[s]]          # shape cue -> partner colour's input vector
    for c in range(NS):
        T[NS + c] = X[inv[c]]           # colour cue -> partner shape's one-hot
    return X, T


def train(X, T, wd, seed):
    import torch
    torch.manual_seed(seed)
    net = torch.nn.Sequential(torch.nn.Linear(X.shape[1], 32), torch.nn.Tanh(), torch.nn.Linear(32, 32), torch.nn.Tanh(), torch.nn.Linear(32, X.shape[1]))
    opt = torch.optim.Adam(net.parameters(), lr=1e-2, weight_decay=wd); Xt = torch.tensor(X); Tt = torch.tensor(T)
    for _ in range(STEPS):
        loss = ((net(Xt) - Tt) ** 2).sum(1).mean(); opt.zero_grad(); loss.backward(); opt.step()
    with torch.no_grad():
        O = net(Xt).numpy(); H1 = net[:2](Xt[:NS]).numpy(); H2 = net[:4](Xt[:NS]).numpy()
    D = np.linalg.norm(O[:, None] - T[None], axis=2); fit = bool((D.argmin(1) == np.arange(len(T))).all())
    return fit, H1, H2


def run():
    RAW.mkdir(parents=True, exist_ok=True); rows = []
    for arm, (mode, wd) in ARMS.items():
        for s in range(SEEDS):
            perm = np.random.default_rng(21_900 + s).permutation(NS); X, T = data(mode, perm)
            fit, H1, H2 = train(X, T, wd, 21_900 + s)
            rows.append({"arm": arm, "seed": s, "fit": fit, "inherit_l1": S219.inheritance(H1, perm), "inherit_l2": S219.inheritance(H2, perm)})
        print(arm, np.mean([r["inherit_l1"] for r in rows if r["arm"] == arm and r["fit"]]), flush=True)
    (RAW / "rows.json").write_text(json.dumps(rows))


def analyse():
    R = json.loads((RAW / "rows.json").read_text()); prev = json.loads(S219.OUT.read_text())["mean_inheritance"]["A"]; m = {}; m2 = {}; n = {}
    for a in ARMS:
        F = [r for r in R if r["arm"] == a and r["fit"]]; n[a] = len(F)
        m[a] = float(np.mean([r["inherit_l1"] for r in F])) if F else None; m2[a] = float(np.mean([r["inherit_l2"] for r in F])) if F else None
    ok = lambda *a: all(n[x] >= 10 for x in a)
    v = {"H220.1": "NO VERDICT" if not ok("A") else ("HELD" if m["A"] >= 0.5 else ("BROKEN" if m["A"] <= 0.2 else "NEITHER")),
         "H220.2": "NO VERDICT" if not ok("A", "B") else ("HELD" if m["A"] - m["B"] >= 0.3 else ("BROKEN" if m["A"] - m["B"] <= 0.1 else "NEITHER")),
         "H220.3": "NO VERDICT" if not ok("A") else ("HELD" if m["A"] - prev >= 0.3 else ("BROKEN" if m["A"] - prev <= 0.1 else "NEITHER"))}
    res = {"mean_inheritance_l1": m, "mean_inheritance_l2": m2, "spike219_A": prev, "n_fit": n, "verdicts": v}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
