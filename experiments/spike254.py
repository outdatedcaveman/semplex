"""Spike 254: choose pretraining donors by edit cost on real data (F2). See SPIKE_254_REPORT.md."""
import json, pathlib, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.optimize import linprog
from scipy.stats import spearmanr
from experiments import spike36 as S36
from experiments import spike101 as S101

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike254_raw"
OUT = ROOT / "experiments" / "results" / "spike254.json"
n, K, m, SEEDS = 6, 64, 8, 10
XS = (2 * S36.pts(n) - 1).astype(np.float32)


def dictionary(ndir=1000):
    rng = np.random.default_rng(25_401); U = rng.standard_normal((ndir, n + 1)); U /= np.linalg.norm(U, axis=1, keepdims=True)
    XA = np.c_[XS, np.ones(K)]; S = (1.0, 2.0, 4.0, 8.0)
    return np.concatenate([np.tanh(r * (XA @ U.T)) for r in S], 1), np.concatenate([np.full(ndir, r) for r in S])


PHI, COST = dictionary()


def train(Y, C, p=None, seed=0, steps=3000, lr=0.03, out_scale=0.5):
    B = len(Y); rng = np.random.default_rng(seed)
    if p is None:
        p = {"W1": rng.normal(0, 0.5, (B, m, n)).astype(np.float32), "b1": rng.normal(0, 0.5, (B, m)).astype(np.float32),
             "W2": rng.normal(0, out_scale, (B, m)).astype(np.float32), "b2": np.zeros(B, np.float32)}
    p = {k: v.copy() for k, v in p.items()}
    mo = {k: np.zeros_like(v) for k, v in p.items()}; ve = {k: np.zeros_like(x) for k, x in p.items()}
    for t in range(1, steps + 1):
        pre = np.einsum("bhn,xn->bxh", p["W1"], XS) + p["b1"][:, None, :]; h = np.tanh(pre); d = 1 - h * h
        z = np.einsum("bxh,bh->bx", h, p["W2"]) + p["b2"][:, None]
        dz = (1 / (1 + np.exp(-np.clip(z, -60, 60))) - Y) * C / C.sum(1, keepdims=True)
        g = {"W2": np.einsum("bx,bxh->bh", dz, h), "b2": dz.sum(1)}; dh = dz[:, :, None] * p["W2"][:, None, :] * d
        g["W1"] = np.einsum("bxh,xn->bhn", dh, XS); g["b1"] = dh.sum(1)
        for k in p:
            mo[k] = 0.9 * mo[k] + 0.1 * g[k]; ve[k] = 0.999 * ve[k] + 0.001 * g[k] ** 2
            p[k] = p[k] - lr * (mo[k] / (1 - 0.9 ** t)) / (np.sqrt(ve[k] / (1 - 0.999 ** t)) + 1e-8) - lr * 0.03 * p[k]
    pre = np.einsum("bhn,xn->bxh", p["W1"], XS) + p["b1"][:, None, :]
    z = np.einsum("bxh,bh->bx", np.tanh(pre), p["W2"]) + p["b2"][:, None]
    return p, z


def bitsarr(f):
    return np.array([(f >> x) & 1 for x in range(K)], np.float32)


def donors():
    cache = RAW / "donors.npz"
    if cache.exists():
        d = np.load(cache, allow_pickle=True); return d["P"].item(), d["Z"]
    T = S101.tasks(); P, Z = {}, []
    for e, ds in enumerate(S101.DATASETS):
        t0 = T[ds][0]; f = t0["f"]; obs = t0["care"] | t0["held"]
        Y = np.tile(bitsarr(f), (SEEDS, 1)); C = np.tile(bitsarr(obs), (SEEDS, 1))
        p, z = train(Y, C, seed=25_400 + e); P[ds] = p; Z.append(z)
        print("donor", ds, "fit", float((((z >= 0) == Y.astype(bool)) | (C == 0)).all(1).mean()), flush=True)
    RAW.mkdir(parents=True, exist_ok=True); np.savez(cache, P=np.array(P, dtype=object), Z=np.array(Z)); return P, np.array(Z)


def edit_cost(args):
    f, care, fA = args
    seen = [x for x in range(K) if (care >> x) & 1]; y = np.array([2 * ((f >> x) & 1) - 1 for x in seen], float)
    P = PHI[seen]; obj = np.concatenate([COST, COST, [0.0, 0.0]]); A = -np.c_[y[:, None] * P, -y[:, None] * P, y, -y]
    r = linprog(obj, A_ub=A, b_ub=-(1 - y * fA[seen]), bounds=(0, None), method="highs")
    return float(r.fun) if r.status == 0 else np.nan


def run(ds):
    P, Z = donors(); T = S101.tasks()[ds]; di = S101.DATASETS.index(ds); others = [e for e in range(6) if e != di]
    jobs = [(t["f"], t["care"], Z[e][j]) for t in T for e in others for j in range(SEEDS)]
    with ProcessPoolExecutor(2) as ex:
        E = np.array(list(ex.map(edit_cost, jobs, chunksize=20))).reshape(len(T), len(others), SEEDS)
    acc = np.zeros((len(T), len(others))); fit = np.zeros((len(T), len(others)))
    for k, e in enumerate(others):
        pe = P[S101.DATASETS[e]]; rep = {kk: np.tile(v, (len(T),) + (1,) * (v.ndim - 1)) for kk, v in pe.items()}
        Y = np.repeat(np.array([bitsarr(t["f"]) for t in T]), SEEDS, 0); C = np.repeat(np.array([bitsarr(t["care"]) for t in T]), SEEDS, 0)
        _, z = train(Y, C, p=rep)
        out = z >= 0; ok = ((out == Y.astype(bool)) | (C == 0)).all(1)
        for i, t in enumerate(T):
            H = bitsarr(t["held"]).astype(bool); sl = slice(i * SEEDS, (i + 1) * SEEDS); good = ok[sl]
            fit[i, k] = good.mean(); acc[i, k] = (out[sl][good][:, H] == Y[sl][good][:, H].astype(bool)).mean() if good.any() else np.nan
        print(ds, "donor", S101.DATASETS[e], "fit", float(ok.mean()), flush=True)
    RAW.mkdir(parents=True, exist_ok=True)
    (RAW / f"{ds}.json").write_text(json.dumps({"others": others, "E": np.nanmean(E, 2).tolist(), "acc": acc.tolist(), "fit": fit.tolist()}))


def analyse():
    T = S101.tasks(); rng = np.random.default_rng(25_402); res = {"datasets": {}}; ok = True; rhos = []
    for ds in S101.DATASETS:
        R = json.loads((RAW / f"{ds}.json").read_text()); E = np.array(R["E"]); A = np.array(R["acc"]); F = np.array(R["fit"])
        N = json.loads((S101.RAW / f"nets_{ds}.json").read_text()); out = np.array(N["out"], bool); nf = np.array(N["fit"], bool)
        fresh, sel, rnd = [], [], []
        for i, t in enumerate(T[ds]):
            H = bitsarr(t["held"]).astype(bool); tr = bitsarr(t["f"]).astype(bool)
            rows = [out[i * SEEDS + j][H] == tr[H] for j in range(SEEDS) if nf[i * SEEDS + j]]
            fresh.append(np.mean(rows) if rows else np.nan)
            sel.append(A[i, int(np.nanargmin(E[i]))]); rnd.append(A[i, int(rng.integers(0, A.shape[1]))])
            if np.isfinite(E[i]).sum() >= 3 and np.isfinite(A[i]).sum() >= 3:
                r = spearmanr(E[i], A[i], nan_policy="omit").correlation
                if np.isfinite(r):
                    rhos.append(r)
        d = {"fresh": float(np.nanmean(fresh)), "selected": float(np.nanmean(sel)), "random": float(np.nanmean(rnd)),
             "fit_min": float(F.mean()), "fresh_fit": float(nf.mean())}
        d["d_sel_fresh"] = d["selected"] - d["fresh"]; d["d_sel_rand"] = d["selected"] - d["random"]
        ok &= d["fit_min"] >= 0.8 and d["fresh_fit"] >= 0.8; res["datasets"][ds] = d
    D = list(res["datasets"].values()); rho = float(np.mean(rhos)); r6 = lambda x: round(x, 6); nv = lambda s: "NO VERDICT" if not ok else s
    V = lambda xs: "HELD" if sum(r6(x) >= 0.01 for x in xs) >= 4 else "BROKEN" if sum(x <= 0 for x in xs) >= 3 else "NEITHER"
    res.update({"mean_rho_E_acc": rho, "n_rho": len(rhos)})
    res["verdicts"] = {"H254.1": nv(V([d["d_sel_fresh"] for d in D])), "H254.2": nv(V([d["d_sel_rand"] for d in D])),
                       "H254.3": nv("HELD" if r6(rho) <= -0.30 else "BROKEN" if rho >= 0 else "NEITHER")}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"donors": lambda: donors(), "run": lambda: run(sys.argv[2]), "analyse": analyse}[sys.argv[1]]()
