"""Spike 115 (pre-registered in SPIKE_115_REPORT.md): Plato's Key and its circuit bias beyond the n = 6 atlas:
n = 8 targets (Spike 50 tasks, 64 of 256 inputs seen) and the six real datasets of Spike 101.

  python -m experiments.spike115 run SETTING | analyse      (SETTING in n8 real)
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike36 as S36
from experiments import spike108 as S108

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike115_raw"
OUT = ROOT / "experiments" / "results" / "spike115.json"
SEEDS = 2
ARCHS = {"tanh8": ("tanh", 8), "relu32": ("relu", 32)}


def train(n, TK, act, M, seed):
    K = 1 << n; XS = (2 * S36.pts(n) - 1).astype(np.float64)
    Y = np.array([[(f >> x) & 1 for x in range(K)] for f, _ in TK for _ in range(SEEDS)], float)
    C = np.array([[(c >> x) & 1 for x in range(K)] for _, c in TK for _ in range(SEEDS)], float)
    B = len(Y); rng = np.random.default_rng(seed); sc = np.sqrt(8 / M)
    p = {"W1": rng.normal(0, 0.5, (B, M, n)), "b1": rng.normal(0, 0.5, (B, M)), "W2": rng.normal(0, 0.5 * sc, (B, M)), "b2": np.zeros(B)}
    mo = {k: np.zeros_like(v) for k, v in p.items()}; ve = {k: np.zeros_like(v) for k, v in p.items()}; lr = 0.03 * sc
    for t in range(1, 3001):
        pre = np.einsum("bhn,xn->bxh", p["W1"], XS) + p["b1"][:, None, :]
        h, d = S36.phi(pre, act); z = np.einsum("bxh,bh->bx", h, p["W2"]) + p["b2"][:, None]
        dz = (1 / (1 + np.exp(-np.clip(z, -60, 60))) - Y) * C / C.sum(1, keepdims=True)
        g = {"W2": np.einsum("bx,bxh->bh", dz, h), "b2": dz.sum(1)}
        dh = dz[:, :, None] * p["W2"][:, None, :] * d
        g["W1"] = np.einsum("bxh,xn->bhn", dh, XS); g["b1"] = dh.sum(1)
        for k in p:
            mo[k] = 0.9 * mo[k] + 0.1 * g[k]; ve[k] = 0.999 * ve[k] + 0.001 * g[k] ** 2
            p[k] = p[k] - lr * (mo[k] / (1 - 0.9 ** t)) / (np.sqrt(ve[k] / (1 - 0.999 ** t)) + 1e-8) - lr * 0.03 * p[k]
    pre = np.einsum("bhn,xn->bxh", p["W1"], XS) + p["b1"][:, None, :]; H = S36.phi(pre, act)[0]
    out = (np.einsum("bxh,bh->bx", H, p["W2"]) + p["b2"][:, None]) >= 0
    fit = ((out == Y.astype(bool)) | (C == 0)).all(1)
    return {"H": H, "W2": p["W2"], "b2": p["b2"], "out": out, "fit": fit}


def setting(name):
    if name == "n8":
        from experiments import spike50 as S50
        TK = S50.tasks("n8_s64"); occ = json.loads((S50.RAW / "occam_n8_s64.json").read_text())
        items = [(f, c, ((1 << 256) - 1) & ~c, o) for (f, c), o in zip(TK, occ) if o.get("cost") is not None and o.get("samples", 0) > 0]
        return 8, [(f, c, h, o["p"]) for f, c, h, o in items]
    from experiments import spike101 as S101
    T = S101.tasks(); items = []
    for ds in S101.DATASETS:
        occ = json.loads((S101.RAW / f"occam_{ds}.json").read_text())
        items += [(t["f"], t["care"], t["held"], o["p"]) for t, o in zip(T[ds], occ) if o.get("cost") is not None and o.get("samples", 0) >= 10]
    return 6, items


def run(name):
    RAW.mkdir(parents=True, exist_ok=True)
    n, items = setting(name); K = 1 << n; Th = S36.ntk(n, "tanh")
    TK = [(f, c) for f, c, _, _ in items]
    nets = {k: train(n, TK, act, M, 11_500 + i) for i, (k, (act, M)) in enumerate(ARCHS.items())}
    rng = np.random.default_rng(11_510); pts = []
    for i, (f, c, hmask, p) in enumerate(items):
        seen = np.array([(c >> x) & 1 for x in range(K)], bool); held = np.array([(hmask >> x) & 1 for x in range(K)], bool)
        kp = S36.kpred(Th, n, f, c); pm = np.array(p, float)
        occ_ans = np.where(pm > 0.5, True, np.where(pm < 0.5, False, kp))
        ids = {k: [i * SEEDS + j for j in range(SEEDS) if nets[k]["fit"][i * SEEDS + j]] for k in ARCHS}
        T8, R32 = ids["tanh8"], ids["relu32"]; pairs = []
        if len(T8) >= 2: pairs.append(("tanh8->tanh8", nets["tanh8"], T8[0], nets["tanh8"], T8[1]))
        if T8 and R32: pairs.append(("tanh8->relu32", nets["tanh8"], T8[0], nets["relu32"], R32[0]))
        for pname, na, a, nb, b in pairs:
            Xa, Xb = na["H"][a], nb["H"][b]; da, db = na["out"][a], nb["out"][b]
            maps = {"rot": S108.procrustes(Xa[seen], Xb[seen]), "random": S108.random_map(Xa[seen], Xb[seen], rng),
                    "shuffled": S108.procrustes(Xa[seen], Xb[rng.permutation(np.where(seen)[0])])}
            ys = {k: S108.readout(nb, b, fm(Xa)) for k, fm in maps.items()}
            z_own = Xb @ nb["W2"][b] + nb["b2"][b]
            for x in np.where(held & (da != db))[0]:
                pts.append({"pair": pname, "occam": bool(da[x] == occ_ans[x]), "toward": float(z_own[x] * (1 if da[x] else -1)),
                            **{k: bool(ys[k][x] == da[x]) for k in maps}})
    (RAW / f"{name}.json").write_text(json.dumps({"fit": {k: float(v["fit"].mean()) for k, v in nets.items()}, "points": pts}))
    print(name, len(pts), {k: float(v["fit"].mean()) for k, v in nets.items()})


def stratified(P, nb=4):
    t = np.array([p["toward"] for p in P]); oc = np.array([p["occam"] for p in P]); sc = np.array([p["rot"] for p in P])
    e = np.quantile(t, np.linspace(0, 1, nb + 1)); b = np.clip(np.searchsorted(e, t, side="right") - 1, 0, nb - 1); num = den = 0.0
    for k in range(nb):
        s = b == k; n1, n0 = (s & oc).sum(), (s & ~oc).sum()
        if n1 and n0:
            w = n1 * n0 / (n1 + n0); num += w * (sc[s & oc].mean() - sc[s & ~oc].mean()); den += w
    return (num / den if den else None), float(sc[oc].mean() - sc[~oc].mean()) if oc.any() and (~oc).any() else None


def analyse():
    res = {}
    for name in ("n8", "real"):
        D = json.loads((RAW / f"{name}.json").read_text()); P = D["points"]
        rate = {k: float(np.mean([p[k] for p in P])) for k in ("rot", "random", "shuffled")}
        adj, raw = stratified(P)
        res[name] = {"fit": D["fit"], "n_points": len(P), "transfer": rate, "margin_over_control": rate["rot"] - max(rate["random"], rate["shuffled"]),
                     "asym_stratified": adj, "asym_raw": raw}
    m = min(res[s]["margin_over_control"] for s in res)
    tri = lambda v, hi, lo: "NO VERDICT" if v is None else "HELD" if v >= hi else "BROKEN" if v <= lo else "NEITHER"
    res["verdicts"] = {"H115.1": tri(m, 0.10, 0.03), "H115.2": tri(res["n8"]["asym_stratified"], 0.05, 0.0), "H115.3": tri(res["real"]["asym_stratified"], 0.05, 0.0)}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": lambda: run(sys.argv[2]), "analyse": analyse}[sys.argv[1]]()
