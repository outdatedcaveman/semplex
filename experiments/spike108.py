"""Spike 108 (pre-registered in SPIKE_108_REPORT.md): Plato's Key on the atlas. Rotate one net's hidden "key" into
another net (orthogonal Procrustes + one global scale, fitted on seen inputs) and ask whether the recipient's readout
then outputs the donor's answer on held-out inputs, especially where the two nets disagree. After Hazy Research,
"Plato's Key" (2026-11-25).

  python -m experiments.spike108 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike36 as S36

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike108_raw"
OUT = ROOT / "experiments" / "results" / "spike108.json"
n, K, N_TASKS, SEEDS = 6, 64, 150, 4
ARCHS = {"tanh8": ("tanh", 8), "relu32": ("relu", 32)}
P01 = S36.pts(n)


def tasks():
    occ = json.loads((S36.RAW / "occam_n6.json").read_text())
    keep = [o for o in occ if o["cost"] == 3][:N_TASKS]
    return [(o["f"], o["care"]) for o in keep], keep


def train(TK, act, M, seed):
    XS = (2 * P01 - 1).astype(np.float64)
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
    pre = np.einsum("bhn,xn->bxh", p["W1"], XS) + p["b1"][:, None, :]
    H = S36.phi(pre, act)[0]
    out = (np.einsum("bxh,bh->bx", H, p["W2"]) + p["b2"][:, None]) >= 0
    fit = ((out == Y.astype(bool)) | (C == 0)).all(1)
    return {"H": H, "W2": p["W2"], "b2": p["b2"], "out": out, "fit": fit}


def procrustes(Xa, Xb):
    """Centred semi-orthogonal Procrustes map with one global scale (Plato's Key)."""
    ma, mb = Xa.mean(0), Xb.mean(0); A, Bm = Xa - ma, Xb - mb
    U, _, Vt = np.linalg.svd(A.T @ Bm, full_matrices=False); R = U @ Vt
    s = np.linalg.norm(Bm) / max(np.linalg.norm(A), 1e-12)
    return lambda X: (X - ma) @ R * s + mb


def random_map(Xa, Xb, rng):
    ma, mb = Xa.mean(0), Xb.mean(0); da, db = Xa.shape[1], Xb.shape[1]
    Q, _ = np.linalg.qr(rng.standard_normal((max(da, db), max(da, db)))); R = Q[:da, :db]
    s = np.linalg.norm(Xb - mb) / max(np.linalg.norm(Xa - ma), 1e-12)
    return lambda X: (X - ma) @ R * s + mb


def ridge(Xa, Xb, lam=1e-2):
    ma, mb = Xa.mean(0), Xb.mean(0); A, Bm = Xa - ma, Xb - mb
    W = np.linalg.solve(A.T @ A + lam * np.eye(A.shape[1]), A.T @ Bm)
    return lambda X: (X - ma) @ W + mb


def readout(net, b, Hx):
    return (Hx @ net["W2"][b] + net["b2"][b]) >= 0


def pair_scores(na, a, nb, b, seen, held, occ_ans, rng):
    Xa, Xb = na["H"][a], nb["H"][b]; da, db = na["out"][a], nb["out"][b]
    maps = {"rot": procrustes(Xa[seen], Xb[seen]), "ridge": ridge(Xa[seen], Xb[seen]), "random": random_map(Xa[seen], Xb[seen], rng)}
    perm = rng.permutation(np.where(seen)[0]); maps["shuffled"] = procrustes(Xa[seen], Xb[perm])
    dis = held & (da != db)
    r = {"n_held": int(held.sum()), "n_dis": int(dis.sum())}
    for k, f in maps.items():
        y = readout(nb, b, f(Xa))
        r[f"all_{k}"] = float((y == da)[held].mean())
        r[f"dis_{k}"] = float((y == da)[dis].mean()) if dis.any() else None
        if k == "rot" and dis.any():
            occ_d = dis & (da == occ_ans); non_d = dis & (da != occ_ans)
            r["dis_rot_donor_occam"] = float((y == da)[occ_d].mean()) if occ_d.any() else None
            r["dis_rot_donor_nonoccam"] = float((y == da)[non_d].mean()) if non_d.any() else None
            r["n_dis_occam"], r["n_dis_nonoccam"] = int(occ_d.sum()), int(non_d.sum())
    return r, maps["rot"]


def run():
    RAW.mkdir(parents=True, exist_ok=True)
    TK, occ = tasks(); Th = S36.ntk(n, "tanh")
    nets = {k: train(TK, act, M, 10_800 + i) for i, (k, (act, M)) in enumerate(ARCHS.items())}
    rng = np.random.default_rng(10_810); rows = []
    for i, ((f, c), o) in enumerate(zip(TK, occ)):
        seen = np.array([(c >> x) & 1 for x in range(K)], bool); held = ~seen
        kp = S36.kpred(Th, n, f, c); pm = np.array(o["preds"], float).mean(0)
        occ_ans = np.where(pm > 0.5, True, np.where(pm < 0.5, False, kp))
        ids = {k: [i * SEEDS + j for j in range(SEEDS) if nets[k]["fit"][i * SEEDS + j]] for k in ARCHS}
        T8, R32 = ids["tanh8"], ids["relu32"]
        pairs = []
        if len(T8) >= 2: pairs.append(("tanh8->tanh8", "tanh8", T8[0], "tanh8", T8[1]))
        if len(R32) >= 2: pairs.append(("relu32->relu32", "relu32", R32[0], "relu32", R32[1]))
        if T8 and R32:
            pairs.append(("tanh8->relu32", "tanh8", T8[0], "relu32", R32[0]))
            pairs.append(("relu32->tanh8", "relu32", R32[0], "tanh8", T8[0]))
        for name, ka, a, kb, b in pairs:
            r, _ = pair_scores(nets[ka], a, nets[kb], b, seen, held, occ_ans, rng); r.update({"task": i, "pair": name}); rows.append(r)
        if len(T8) >= 2 and R32:   # chain tanh8[0] -> relu32[0] -> tanh8[1] against direct tanh8[0] -> tanh8[1]
            A_, M_, C_ = nets["tanh8"]["H"][T8[0]], nets["relu32"]["H"][R32[0]], nets["tanh8"]["H"][T8[1]]
            f1, f2, fd = procrustes(A_[seen], M_[seen]), procrustes(M_[seen], C_[seen]), procrustes(A_[seen], C_[seen])
            da, dc = nets["tanh8"]["out"][T8[0]], nets["tanh8"]["out"][T8[1]]; dis = held & (da != dc)
            yc, yd = readout(nets["tanh8"], T8[1], f2(f1(A_))), readout(nets["tanh8"], T8[1], fd(A_))
            rows.append({"task": i, "pair": "chain", "all_chain": float((yc == da)[held].mean()), "all_direct": float((yd == da)[held].mean()),
                         "dis_chain": float((yc == da)[dis].mean()) if dis.any() else None, "dis_direct": float((yd == da)[dis].mean()) if dis.any() else None,
                         "n_dis": int(dis.sum())})
    (RAW / "rows.json").write_text(json.dumps({"rows": rows, "fit": {k: float(v["fit"].mean()) for k, v in nets.items()}}))
    print("rows", len(rows), {k: float(v["fit"].mean()) for k, v in nets.items()})


def pooled(R, key, wkey="n_dis"):
    num = sum(r[key] * r[wkey] for r in R if r.get(key) is not None); den = sum(r[wkey] for r in R if r.get(key) is not None)
    return num / den if den else None, den


def analyse():
    D = json.loads((RAW / "rows.json").read_text()); R = D["rows"]; res = {"fit": D["fit"], "pairs": {}}
    for name in ("tanh8->tanh8", "relu32->relu32", "tanh8->relu32", "relu32->tanh8"):
        Rp = [r for r in R if r["pair"] == name]
        e = {f"dis_{k}": pooled(Rp, f"dis_{k}")[0] for k in ("rot", "ridge", "random", "shuffled")}
        e.update({f"all_{k}": float(np.mean([r[f"all_{k}"] for r in Rp])) for k in ("rot", "ridge", "random", "shuffled")})
        e["n_dis_points"] = pooled(Rp, "dis_rot")[1]
        e["dis_rot_donor_occam"] = pooled(Rp, "dis_rot_donor_occam", "n_dis_occam")[0]
        e["dis_rot_donor_nonoccam"] = pooled(Rp, "dis_rot_donor_nonoccam", "n_dis_nonoccam")[0]
        res["pairs"][name] = e
    Rc = [r for r in R if r["pair"] == "chain"]
    res["chain"] = {"dis_chain": pooled(Rc, "dis_chain")[0], "dis_direct": pooled(Rc, "dis_direct")[0],
                    "all_chain": float(np.mean([r["all_chain"] for r in Rc])), "all_direct": float(np.mean([r["all_direct"] for r in Rc]))}
    P = res["pairs"]; same = P["tanh8->tanh8"]; cross = [P["tanh8->relu32"], P["relu32->tanh8"]]
    ctrl = max(same["dis_random"], same["dis_shuffled"])
    v1 = "HELD" if same["dis_rot"] >= 0.3 and same["dis_rot"] - ctrl >= 0.2 else "BROKEN" if same["dis_rot"] - ctrl <= 0.05 else "NEITHER"
    gap = max(p["dis_ridge"] - p["dis_rot"] for p in P.values())
    v2 = "HELD" if gap <= 0.05 else "BROKEN" if gap >= 0.15 else "NEITHER"
    cr = min(c["dis_rot"] for c in cross)
    v3 = "HELD" if cr >= 0.25 else "BROKEN" if cr <= 0.1 else "NEITHER"
    ratio = res["chain"]["dis_chain"] / max(res["chain"]["dis_direct"], 1e-12)
    v4 = "HELD" if ratio >= 0.9 else "BROKEN" if ratio <= 0.7 else "NEITHER"
    asym = [p["dis_rot_donor_occam"] - p["dis_rot_donor_nonoccam"] for p in P.values() if p["dis_rot_donor_occam"] is not None and p["dis_rot_donor_nonoccam"] is not None]
    a = float(np.median(asym)) if asym else None
    v5 = "NO VERDICT" if a is None else "HELD" if a >= 0.1 else "BROKEN" if a <= 0 else "NEITHER"
    res["chain_ratio"] = ratio; res["occam_asymmetry_median_over_pairs"] = a
    res["verdicts"] = {"H108.1": v1, "H108.2": v2, "H108.3": v3, "H108.4": v4, "H108.5": v5}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
