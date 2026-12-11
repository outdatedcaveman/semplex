"""Spike 219 (pre-registered in SPIKE_219_REPORT.md): does a learned association inherit its partner's circular geometry?

  python -m experiments.spike219 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike219_raw"
OUT = ROOT / "experiments" / "results" / "spike219.json"
NS, SEEDS, STEPS = 8, 20, 2000
ARMS = {"A": ("circle", 0.0), "B": ("onehot", 0.0), "C": ("circle", 1e-3)}


def data(mode, perm):
    th = 2 * np.pi * np.arange(NS) / NS
    col = np.c_[np.cos(th), np.sin(th)] if mode == "circle" else np.eye(NS)
    dc = col.shape[1]; X = []; Y = []
    for s in range(NS):  # shape cue -> partner colour label (8 + colour index)
        x = np.zeros(NS + dc); x[s] = 1; X.append(x); Y.append(NS + perm[s])
    inv = np.argsort(perm)
    for c in range(NS):  # colour cue -> partner shape label
        x = np.zeros(NS + dc); x[NS:] = col[c]; X.append(x); Y.append(inv[c])
    return np.array(X, np.float32), np.array(Y)


def train(X, Y, wd, seed):
    import torch
    torch.manual_seed(seed)
    net = torch.nn.Sequential(torch.nn.Linear(X.shape[1], 32), torch.nn.Tanh(), torch.nn.Linear(32, 32), torch.nn.Tanh(), torch.nn.Linear(32, 2 * NS))
    opt = torch.optim.Adam(net.parameters(), lr=1e-2, weight_decay=wd); Xt = torch.tensor(X); Yt = torch.tensor(Y)
    for _ in range(STEPS):
        loss = torch.nn.functional.cross_entropy(net(Xt), Yt); opt.zero_grad(); loss.backward(); opt.step()
    with torch.no_grad():
        fit = bool((net(Xt).argmax(1) == Yt).all()); H = net[:4](Xt[:NS]).numpy()
    return fit, H


def inheritance(H, perm):
    from scipy.stats import spearmanr
    iu = np.triu_indices(NS, 1); D = np.linalg.norm(H[:, None] - H[None], axis=2)[iu]
    k = perm; dk = np.abs(k[:, None] - k[None]); C = np.minimum(dk, NS - dk)[iu]
    return float(spearmanr(D, C).correlation)


def run():
    RAW.mkdir(parents=True, exist_ok=True); rows = []
    for arm, (mode, wd) in ARMS.items():
        for s in range(SEEDS):
            perm = np.random.default_rng(21_900 + s).permutation(NS); X, Y = data(mode, perm)
            fit, H = train(X, Y, wd, 21_900 + s)
            rows.append({"arm": arm, "seed": s, "fit": fit, "inherit": inheritance(H, perm)})
        print(arm, np.mean([r["inherit"] for r in rows if r["arm"] == arm and r["fit"]]), flush=True)
    (RAW / "rows.json").write_text(json.dumps(rows))


def analyse():
    R = json.loads((RAW / "rows.json").read_text()); m = {}; n = {}
    for a in ARMS:
        v = [r["inherit"] for r in R if r["arm"] == a and r["fit"]]; n[a] = len(v); m[a] = float(np.mean(v)) if v else None
    ok = lambda *a: all(n[x] >= 10 for x in a)
    v = {"H219.1": "NO VERDICT" if not ok("A") else ("HELD" if m["A"] >= 0.5 else ("BROKEN" if m["A"] <= 0.2 else "NEITHER")),
         "H219.2": "NO VERDICT" if not ok("A", "B") else ("HELD" if m["A"] - m["B"] >= 0.3 else ("BROKEN" if m["A"] - m["B"] <= 0.1 else "NEITHER")),
         "H219.3": "NO VERDICT" if not ok("A", "C") else ("HELD" if m["C"] - m["A"] >= 0.1 else ("BROKEN" if m["C"] - m["A"] <= 0 else "NEITHER"))}
    res = {"mean_inheritance": m, "n_fit": n, "verdicts": v}; OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
