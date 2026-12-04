"""Spike 103 (pre-registered in SPIKE_103_REPORT.md): are trained hidden units matched to minimum-circuit units
beyond a rotation? Axis-sensitive test after de Varda et al., arXiv:2611.26920.

  python -m experiments.spike103 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from cerp import kernel, netsolve
from experiments import spike36 as S36

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike103_raw"
OUT = ROOT / "experiments" / "results" / "spike103.json"
n, K, M, SEEDS, N_TASKS, N_CIRC, N_ROT = 6, 64, 8, 10, 100, 5, 20
P01 = S36.pts(n)


def tasks():
    occ = json.loads((S36.RAW / "occam_n6.json").read_text())
    return [(o["f"], o["care"]) for o in occ if o["cost"] == 3][:N_TASKS]


def circuit_units(f, care):
    """Hidden-unit profiles (step outputs on all 64 inputs) of up to N_CIRC sampled minimum circuits (2 hidden units)."""
    out = []
    spec = netsolve.layered(n, [2])
    for s in range(N_CIRC):
        st, a = netsolve.solve(f & care, n, spec, W=4, care=care, time_limit=10, rand_obj=s, workers=1)
        if a is None:
            continue
        hid = [nr for nr in a["body"]["neurons"] if all(r < n for r in nr["in"])]
        prof = [np.array([float(sum(w * P01[x, r] for w, r in zip(nr["w"], nr["in"])) + nr["b"] >= 0) for x in range(K)]) for nr in hid]
        y = np.array([kernel.evaluate(a, {f"x{i}": int(P01[x, i]) for i in range(n)}) for x in range(K)], bool)
        if all(y[x] == bool((f >> x) & 1) for x in range(K) if (care >> x) & 1) and len(prof) == 2:
            out.append([p.tolist() for p in prof])
    return out


def train(TK, seed):
    """spike36.train (tanh, width 8, AdamW lr 0.03, wd 0.03, 3000 steps), returning first-layer params at init and end."""
    XS = (2 * P01 - 1).astype(np.float32)
    Y = np.array([[(f >> x) & 1 for x in range(K)] for f, _ in TK for _ in range(SEEDS)], np.float32)
    C = np.array([[(c >> x) & 1 for x in range(K)] for _, c in TK for _ in range(SEEDS)], np.float32)
    B = len(Y); rng = np.random.default_rng(seed)
    p = {"W1": rng.normal(0, 0.5, (B, M, n)).astype(np.float32), "b1": rng.normal(0, 0.5, (B, M)).astype(np.float32),
         "W2": rng.normal(0, 0.5, (B, M)).astype(np.float32), "b2": np.zeros(B, np.float32)}
    init = {k: v.copy() for k, v in p.items()}
    mo = {k: np.zeros_like(v) for k, v in p.items()}; ve = {k: np.zeros_like(v) for k, v in p.items()}
    lr = 0.03
    for t in range(1, 3001):
        pre = np.einsum("bhn,xn->bxh", p["W1"], XS) + p["b1"][:, None, :]
        h, d = S36.phi(pre, "tanh"); z = np.einsum("bxh,bh->bx", h, p["W2"]) + p["b2"][:, None]
        dz = (1 / (1 + np.exp(-np.clip(z, -60, 60))) - Y) * C / C.sum(1, keepdims=True)
        g = {"W2": np.einsum("bx,bxh->bh", dz, h), "b2": dz.sum(1)}
        dh = dz[:, :, None] * p["W2"][:, None, :] * d
        g["W1"] = np.einsum("bxh,xn->bhn", dh, XS); g["b1"] = dh.sum(1)
        for k in p:
            mo[k] = 0.9 * mo[k] + 0.1 * g[k]; ve[k] = 0.999 * ve[k] + 0.001 * g[k] ** 2
            p[k] = p[k] - lr * (mo[k] / (1 - 0.9 ** t)) / (np.sqrt(ve[k] / (1 - 0.999 ** t)) + 1e-8) - lr * 0.03 * p[k]
    pre = np.einsum("bhn,xn->bxh", p["W1"], XS) + p["b1"][:, None, :]
    out = (np.einsum("bxh,bh->bx", np.tanh(pre), p["W2"]) + p["b2"][:, None]) >= 0
    fit = ((out == Y.astype(bool)) | (C == 0)).all(1)
    hid = lambda q: np.tanh(np.einsum("bhn,xn->bxh", q["W1"], XS) + q["b1"][:, None, :])
    return hid(p), hid(init), fit


def _corrs(H, t):
    Hc = H - H.mean(0); tc = t - t.mean()
    den = np.linalg.norm(Hc, axis=0) * np.linalg.norm(tc)
    return np.abs(Hc.T @ tc) / np.maximum(den, 1e-12)


def match(H, units):
    return float(np.mean([_corrs(H, np.array(u)).max() for u in units]))


def ceiling(H, units):
    Hc = H - H.mean(0); r = []
    for u in units:
        t = np.array(u) - np.mean(u); coef, *_ = np.linalg.lstsq(Hc, t, rcond=None)
        r.append(np.linalg.norm(Hc @ coef) / max(np.linalg.norm(t), 1e-12))
    return float(np.mean(r))


def scores(H, circs, rng):
    nat = max(match(H, c) for c in circs)
    Hc = H - H.mean(0)
    rot = float(np.mean([max(match(Hc @ S36_haar(rng), c) for c in circs) for _ in range(N_ROT)]))
    ceil = max(ceiling(H, c) for c in circs)
    return nat, rot, ceil


def S36_haar(rng):
    Q, R = np.linalg.qr(rng.standard_normal((M, M))); d = np.sign(np.diag(R)); d[d == 0] = 1
    return Q * d


def run():
    RAW.mkdir(parents=True, exist_ok=True)
    TK = tasks()
    cf = RAW / "circuits.json"
    if not cf.exists():
        cf.write_text(json.dumps([circuit_units(f, c) for f, c in TK]))
    circ = json.loads(cf.read_text())
    Ht, Hi, fit = train(TK, 10_300)
    rng = np.random.default_rng(10_301); rows = []
    for i in range(len(TK)):
        if not circ[i]:
            continue
        mis = circ[(i + 1) % len(TK)] or circ[(i + 2) % len(TK)]
        for j in range(SEEDS):
            b = i * SEEDS + j
            if not fit[b]:
                continue
            nt, rt, ct = scores(Ht[b], circ[i], rng)
            ni, ri, _ = scores(Hi[b], circ[i], rng)
            nm, rm, _ = scores(Ht[b], mis, rng)
            rows.append({"task": i, "seed": j, "native": nt, "rot": rt, "ceil": ct, "init_native": ni, "init_rot": ri,
                         "mis_native": nm, "mis_rot": rm})
    (RAW / "rows.json").write_text(json.dumps({"rows": rows, "fit": float(fit.mean()), "n_tasks_with_circuits": sum(bool(c) for c in circ)}))
    print("rows", len(rows), "fit", float(fit.mean()))


def analyse():
    D = json.loads((RAW / "rows.json").read_text()); R = D["rows"]
    a = lambda k: np.array([r[k] for r in R])
    priv = a("native") - a("rot"); priv_mis = a("mis_native") - a("mis_rot"); priv_init = a("init_native") - a("init_rot")
    gap = a("ceil") - a("native")
    med = lambda x: float(np.median(x))
    tri = lambda v, hi, lo: "HELD" if v >= hi else "BROKEN" if v <= lo else "NEITHER"
    res = {"n_rows": len(R), "fit": D["fit"], "n_tasks": D["n_tasks_with_circuits"],
           "median": {"native": med(a("native")), "rot": med(a("rot")), "ceil": med(a("ceil")), "privilege": med(priv),
                      "privilege_mismatched": med(priv_mis), "privilege_init": med(priv_init), "ceil_minus_native": med(gap)},
           "share_privilege_positive": float(np.mean(priv > 0))}
    res["verdicts"] = {"H103.1": tri(med(priv), 0.05, 0.0), "H103.2": tri(med(priv - priv_mis), 0.03, 0.0),
                       "H103.3": tri(med(priv - priv_init), 0.03, 0.0), "H103.4": tri(med(gap), 0.05, 0.02)}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
