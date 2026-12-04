"""Spike 120 (pre-registered in SPIKE_120_REPORT.md, commits 00cfca9 / 424bdea): is cross-seed canonicity of the
hidden layer concentrated in the task-symmetric (g-invariant) part? Synesism T4 bet B1.

  python -m experiments.spike120 run RUN        RUN = 1 | 2 (builds tasks, trains nets, saves raw arrays)
  python -m experiments.spike120 analyse        both runs (whichever exist), verdicts + replication status

Spike 121 reuses the tasks and nets saved here.
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from cerp import bounds, kernel_bounds
from experiments import spike36 as S36

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike120_raw"
OUT = ROOT / "experiments" / "results" / "spike120.json"
n, K, N_TASKS, SEEDS, N_SEEN = 6, 64, 150, 4, 48
P01 = S36.pts(n)
ARCHS = {"tanh8": ("tanh", 8), "relu32": ("relu", 32)}
# pre-registered seeds: run -> (task generator, seen sets, tanh nets, relu nets, rotations)
SEEDS_BY_RUN = {1: (12_000, 12_001, 12_010, 12_020, 12_030), 2: (12_100, 12_101, 12_110, 12_120, 12_130)}


# ------------------------------------------------------------------ planted g-invariant tasks

def random_involution(rng):
    """g(x)_i = x_{pi(i)} xor eps_i with pi^2 = id and eps_i = eps_{pi(i)}; returned as an index map on 0..63."""
    while True:
        idx = list(range(n)); rng.shuffle(idx); pi = list(range(n))
        k = int(rng.integers(0, n // 2 + 1))                 # number of transpositions (0 allowed)
        for t in range(k):
            a, b = idx[2 * t], idx[2 * t + 1]; pi[a], pi[b] = b, a
        eps = [0] * n
        for i in range(n):
            if pi[i] >= i:
                e = int(rng.integers(0, 2)); eps[i] = e; eps[pi[i]] = e
        gmap = np.array([sum(((x >> pi[i]) & 1 ^ eps[i]) << i for i in range(n)) for x in range(K)])
        if (gmap != np.arange(K)).any():
            assert (gmap[gmap] == np.arange(K)).all()
            return gmap, pi, eps


def bits_of(y):
    return sum(int(v) << x for x, v in enumerate(y))


def make_tasks(run, exclude=()):
    gseed, sseed = SEEDS_BY_RUN[run][:2]
    rng, rs = np.random.default_rng(gseed), np.random.default_rng(sseed)
    out, seen_f = [], set()
    excl = {(t["f"], t["care"]) for t in exclude}
    while len(out) < N_TASKS:
        g, pi, eps = random_involution(rng)
        w = rng.integers(-3, 4, n); b = int(rng.integers(-6, 7)); o = int(rng.integers(1, 3)); c = int(rng.integers(-4, 3))
        h1 = (P01 @ w + b >= 0).astype(int); h2 = h1[g]
        y = (o * (h1 + h2) + c >= 0).astype(int)
        if not 16 <= y.sum() <= 48 or int((g != np.arange(K)).sum()) < 32:
            continue
        f = bits_of(y)
        if f in seen_f:
            continue
        cert = bounds.not_threshold_cert(n, f)
        if not (cert and kernel_bounds.check_not_threshold(n, f, cert["pos"], cert["neg"]).ok):
            continue
        assert (y[g] == y).all()
        seen = np.zeros(K, bool); seen[rs.choice(K, N_SEEN, replace=False)] = True
        held = np.where(~seen)[0]
        ps = [int(x) for x in held if g[x] != x and seen[g[x]]]
        pu = [int(x) for x in held if g[x] != x and not seen[g[x]]]
        care = bits_of(seen.astype(int))
        if len(ps) < 2 or len(pu) < 2 or (f, care) in excl:
            continue
        seen_f.add(f)
        out.append({"f": f, "care": care, "g": g.tolist(), "pi": pi, "eps": eps, "w": w.tolist(), "b": b, "o": o, "c": c,
                    "partner_seen": ps, "partner_unseen": pu, "fixed_held": [int(x) for x in held if g[x] == x]})
    return out


# ------------------------------------------------------------------ the Spike 36 recipe, returning hidden codes

def train(T, act, M, seed):
    XS = (2 * P01 - 1).astype(np.float64)
    Y = np.array([[(t["f"] >> x) & 1 for x in range(K)] for t in T for _ in range(SEEDS)], float)
    C = np.array([[(t["care"] >> x) & 1 for x in range(K)] for t in T for _ in range(SEEDS)], float)
    B = len(Y); rng = np.random.default_rng(seed); sc = np.sqrt(8 / M)
    p = {"W1": rng.normal(0, 0.5, (B, M, n)), "b1": rng.normal(0, 0.5, (B, M)), "W2": rng.normal(0, 0.5 * sc, (B, M)), "b2": np.zeros(B)}
    H0 = S36.phi(np.einsum("bhn,xn->bxh", p["W1"], XS) + p["b1"][:, None, :], act)[0]
    mo = {k: np.zeros_like(v) for k, v in p.items()}; ve = {k: np.zeros_like(v) for k, v in p.items()}; lr = 0.03 * sc
    for t in range(1, 3001):
        pre = np.einsum("bhn,xn->bxh", p["W1"], XS) + p["b1"][:, None, :]
        h, d = S36.phi(pre, act); z = np.einsum("bxh,bh->bx", h, p["W2"]) + p["b2"][:, None]
        dz = (1 / (1 + np.exp(-np.clip(z, -60, 60))) - Y) * C / C.sum(1, keepdims=True)
        gr = {"W2": np.einsum("bx,bxh->bh", dz, h), "b2": dz.sum(1)}
        dh = dz[:, :, None] * p["W2"][:, None, :] * d
        gr["W1"] = np.einsum("bxh,xn->bhn", dh, XS); gr["b1"] = dh.sum(1)
        for k in p:
            mo[k] = 0.9 * mo[k] + 0.1 * gr[k]; ve[k] = 0.999 * ve[k] + 0.001 * gr[k] ** 2
            p[k] = p[k] - lr * (mo[k] / (1 - 0.9 ** t)) / (np.sqrt(ve[k] / (1 - 0.999 ** t)) + 1e-8) - lr * 0.03 * p[k]
    H = S36.phi(np.einsum("bhn,xn->bxh", p["W1"], XS) + p["b1"][:, None, :], act)[0]
    z = np.einsum("bxh,bh->bx", H, p["W2"]) + p["b2"][:, None]
    out = z >= 0
    fit = ((out == Y.astype(bool)) | (C == 0)).all(1)
    return {"H": H, "H0": H0, "W2": p["W2"], "b2": p["b2"], "z": z, "out": out, "fit": fit}


def run(r):
    RAW.mkdir(parents=True, exist_ok=True)
    excl = json.loads((RAW / "tasks_run1.json").read_text()) if r == 2 else ()
    T = make_tasks(r, excl)
    (RAW / f"tasks_run{r}.json").write_text(json.dumps(T))
    seeds = SEEDS_BY_RUN[r]
    for i, (k, (act, M)) in enumerate(ARCHS.items()):
        net = train(T, act, M, seeds[2 + i])
        np.savez_compressed(RAW / f"nets_run{r}_{k}.npz", **{kk: np.asarray(v) for kk, v in net.items()})
        print("run", r, k, "fit", float(net["fit"].mean()), flush=True)


def load(r):
    T = json.loads((RAW / f"tasks_run{r}.json").read_text())
    nets = {k: dict(np.load(RAW / f"nets_run{r}_{k}.npz")) for k in ARCHS}
    return T, nets


# ------------------------------------------------------------------ canonicity, split by g

def _best_abs_corr(A, B):
    """For each column of A (variance >= 1e-6), max over columns of B of |corr|; B columns with ~0 variance give 0."""
    A = A - A.mean(0); B = B - B.mean(0)
    va, vb = (A ** 2).mean(0), (B ** 2).mean(0)
    keep = va >= 1e-6
    if not keep.any():
        return None
    num = A[:, keep].T @ B / len(A)
    den = np.sqrt(np.outer(va[keep], np.where(vb > 0, vb, np.inf)))
    return np.abs(num / den).max(1).mean()


def privilege(A, B, R_list):
    nat = _best_abs_corr(A, B)
    if nat is None:
        return None
    Bc = B - B.mean(0)
    rot = [_best_abs_corr(A, Bc @ R) for R in R_list]
    return nat - float(np.mean(rot))


def haar(m, rng):
    Q, Rr = np.linalg.qr(rng.standard_normal((m, m)))
    return Q * np.sign(np.diag(Rr))


def split(H, g):
    P = 0.5 * (H + H[g]); return P, H - P


def task_scores(HA_list, g, R_list):
    """Per ordered pair: privilege_P, privilege_Q, D. Returns the per-task medians."""
    rows = []
    for a in range(len(HA_list)):
        for b in range(len(HA_list)):
            if a == b:
                continue
            Pa, Qa = split(HA_list[a], g); Pb, Qb = split(HA_list[b], g)
            pp, pq = privilege(Pa, Pb, R_list), privilege(Qa, Qb, R_list)
            if pp is None or pq is None:
                continue
            rows.append((pp, pq, pp - pq))
    if not rows:
        return None
    r = np.array(rows)
    return {"priv_P": float(np.median(r[:, 0])), "priv_Q": float(np.median(r[:, 1])), "D": float(np.median(r[:, 2])), "pairs": len(rows)}


def analyse_run(r):
    T, nets = load(r); rng = np.random.default_rng(SEEDS_BY_RUN[r][4]); res = {"fit": {}, "arms": {}}
    for k, (_, M) in ARCHS.items():
        net = nets[k]; res["fit"][k] = float(net["fit"].mean())
        R_list = [haar(M, rng) for _ in range(20)]
        per = []
        for i, t in enumerate(T):
            ids = [i * SEEDS + j for j in range(SEEDS) if net["fit"][i * SEEDS + j]]
            if len(ids) < 2:
                continue
            g = np.array(t["g"]); g_mis = np.array(T[(i + 1) % len(T)]["g"])
            tr = task_scores([net["H"][j] for j in ids], g, R_list)
            init = task_scores([net["H0"][j] for j in ids], g, R_list)
            mis = task_scores([net["H"][j] for j in ids], g_mis, R_list)
            if tr is None:
                continue
            per.append({"task": i, **tr, "D_init": init["D"] if init else None, "D_mis": mis["D"] if mis else None,
                        "orbits": int(len({min(x, int(g[x])) for x in range(K)}))})
        med = lambda key: float(np.median([p[key] for p in per if p[key] is not None]))
        res["arms"][k] = {"tasks": len(per), "median_D": med("D"), "median_priv_P": med("priv_P"), "median_priv_Q": med("priv_Q"),
                          "median_D_minus_mis": float(np.median([p["D"] - p["D_mis"] for p in per if p["D_mis"] is not None])),
                          "median_D_minus_init": float(np.median([p["D"] - p["D_init"] for p in per if p["D_init"] is not None])),
                          "D_quartiles": [float(q) for q in np.percentile([p["D"] for p in per], [25, 50, 75])],
                          "per_task": per}
    a, rr = res["arms"]["tanh8"], res["arms"]["relu32"]
    v1 = "HELD" if a["median_D"] >= 0.04 and a["median_priv_Q"] <= 0.01 else "BROKEN" if a["median_D"] <= 0 or a["median_priv_Q"] >= 0.03 else "NEITHER"
    v2 = "HELD" if a["median_D_minus_mis"] >= 0.03 else "BROKEN" if a["median_D_minus_mis"] <= 0 else "NEITHER"
    v3 = "HELD" if a["median_D_minus_init"] >= 0.03 else "BROKEN" if a["median_D_minus_init"] <= 0 else "NEITHER"
    v4 = "HELD" if rr["median_D"] >= 0.04 and rr["median_priv_Q"] <= 0.01 else "BROKEN" if rr["median_D"] <= 0 else "NEITHER"
    res["verdicts"] = {"H120.1": v1, "H120.2": v2, "H120.3": v3, "H120.4": v4}
    return res


def replication(v1, v2):
    if "NEITHER" in (v1, v2):
        return "unsettled"
    return "replicated" if v1 == v2 else "not replicated"


def analyse():
    res = {}
    for r in (1, 2):
        if (RAW / f"nets_run{r}_tanh8.npz").exists():
            res[f"run{r}"] = analyse_run(r)
    if "run1" in res and "run2" in res:
        res["replication_H120.1"] = replication(res["run1"]["verdicts"]["H120.1"], res["run2"]["verdicts"]["H120.1"])
    slim = {k: ({kk: ({a: {x: y for x, y in arm.items() if x != "per_task"} for a, arm in vv.items()} if kk == "arms" else vv)
                 for kk, vv in v.items()} if isinstance(v, dict) else v) for k, v in res.items()}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(slim, indent=1))


if __name__ == "__main__":
    if sys.argv[1] == "run":
        run(int(sys.argv[2]))
    else:
        analyse()
