"""Spike 218 (pre-registered in SPIKE_218_REPORT.md): prospective path-norm law at n = 6, beta frozen from n = 4.

  python -m experiments.spike218 nets | pn K/N | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np
from scipy.optimize import linprog

from cerp import loglin
from experiments import spike36 as S36

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike218_raw"
OUT = ROOT / "experiments" / "results" / "spike218.json"
n, K, SEEDS, NT, NSEEN = 6, 64, 10, 100, 58
BETA4, KAPPA4 = 3.2557, 0.8568
SCALES = (1.0, 2.0, 4.0, 8.0)
XS = (2 * S36.pts(n) - 1).astype(np.float64); XA = np.c_[XS, np.ones(K)]


def tasks():
    out = []
    for i, f in enumerate(S36.tasks(n)[:NT]):
        f = f[0] if isinstance(f, (tuple, list)) else f
        seen = np.random.default_rng(21_800 + i).choice(K, NSEEN, replace=False)
        out.append((int(f), int(sum(1 << int(x) for x in seen))))
    return out


def nets():
    RAW.mkdir(parents=True, exist_ok=True); T = tasks()
    out, fit = S36.train(n, T, "tanh", SEEDS, 8, 0.03, 0.5, 21_810)
    bits = [int(sum(int(b) << x for x, b in enumerate(o))) for o in out]
    (RAW / "nets.json").write_text(json.dumps({"tasks": T, "nets": bits, "fit": fit.tolist()})); print("fit", float(fit.mean()))


def completions(f, c):
    held = [x for x in range(K) if not (c >> x) & 1]; base = f & c
    return held, [base | sum(1 << x for t, x in enumerate(held) if (b >> t) & 1) for b in range(1 << len(held))]


def dictionary(ndir=2000):
    rng = np.random.default_rng(15_500); U = rng.standard_normal((ndir, n + 1)); U /= np.linalg.norm(U, axis=1, keepdims=True)
    return np.concatenate([np.tanh(r * (XA @ U.T)) for r in SCALES], 1), np.concatenate([np.full(ndir, r) for r in SCALES])


def pathnorm(g, Phi, cost):
    y = np.array([2 * ((g >> x) & 1) - 1 for x in range(K)], float); m = Phi.shape[1]
    A = -np.c_[y[:, None] * Phi, -y[:, None] * Phi, y, -y]
    res = linprog(np.concatenate([cost, cost, [0.0, 0.0]]), A_ub=A, b_ub=-np.ones(K), bounds=(0, None), method="highs")
    return float(res.fun) if res.status == 0 else None


def pn(part="0/1"):
    k0, K0 = map(int, part.split("/")); D = json.loads((RAW / "nets.json").read_text()); Phi, cost = dictionary()
    fp = RAW / f"pn_{k0}.json"; P = json.loads(fp.read_text()) if fp.exists() else {}
    gs = sorted({g for f, c in D["tasks"] for g in completions(f, c)[1]})
    mine = [g for j, g in enumerate(gs) if j % K0 == k0 and str(g) not in P]
    for t, g in enumerate(mine):
        P[str(g)] = pathnorm(g, Phi, cost)
        if t % 50 == 0:
            fp.write_text(json.dumps(P)); print(k0, t, len(mine), flush=True)
    fp.write_text(json.dumps(P))


def kernel_completion(f, c):
    X = XA; S = X @ X.T / (n + 1); d = np.diag(S)
    Kx = (2 / np.pi) * np.arcsin(2 * S / np.sqrt(np.outer(1 + 2 * d, 1 + 2 * d))) + X @ X.T
    s = [x for x in range(K) if (c >> x) & 1]; y = np.array([2 * ((f >> x) & 1) - 1 for x in s], float)
    a = np.linalg.solve(Kx[np.ix_(s, s)] + 1e-6 * np.eye(len(s)), y)
    return {x: int(Kx[x, s] @ a > 0) for x in range(K) if x not in s}


def analyse():
    D = json.loads((RAW / "nets.json").read_text()); P = {}
    for fp in RAW.glob("pn_*.json"):
        P.update({int(k): v for k, v in json.loads(fp.read_text()).items()})
    G_pn, G_k, nruns, nfail = [], [], 0, 0
    for i, (f, c) in enumerate(D["tasks"]):
        held, comps = completions(f, c); kc = kernel_completion(f, c); idx = {g: t for t, g in enumerate(comps)}
        cnt = np.zeros(len(comps))
        for j in range(SEEDS):
            g = D["nets"][i * SEEDS + j]
            if D["fit"][i * SEEDS + j] and g in idx:
                cnt[idx[g]] += 1
        vals = [P[g] for g in comps if P.get(g) is not None]; top = max(vals) + 1
        pnv = []
        for g in comps:
            if P.get(g) is None:
                nfail += 1; pnv.append(top)
            else:
                pnv.append(P[g])
        G_pn.append((cnt, -np.array(pnv)[:, None])); G_k.append((cnt, -np.array([[sum(((g >> x) & 1) != kc[x] for x in held)] for g in comps], float)))
        nruns += cnt.sum()
    per = lambda th, G: -loglin._terms(np.asarray(th, float), G)[0] / nruns
    ll = {"uniform": float(-np.log(1 << (K - NSEEN))), "kernel_frozen": per([KAPPA4], G_k), "pn_frozen": per([BETA4], G_pn)}
    b6 = float(loglin.fit(G_pn, 1)[0][0]); ll["pn_refit"] = per([b6], G_pn); rel = abs(b6 - BETA4) / BETA4
    d1 = ll["pn_frozen"] - ll["kernel_frozen"]; d2 = ll["pn_frozen"] - ll["uniform"]
    res = {"ll": ll, "beta_refit": b6, "beta_rel_diff": rel, "n_runs": float(nruns), "n_lp_fail": nfail, "fit_rate": float(np.mean(D["fit"])),
           "verdicts": {"H218.1": "HELD" if d1 >= 0.20 else ("BROKEN" if d1 <= 0 else "NEITHER"),
                        "H218.2": "HELD" if d2 >= 0.50 else ("BROKEN" if d2 <= 0 else "NEITHER"),
                        "H218.3": "HELD" if rel <= 0.30 else ("BROKEN" if rel > 0.60 else "NEITHER")}}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"nets": nets, "pn": lambda: pn(*sys.argv[2:]), "analyse": analyse}[sys.argv[1]]()
