"""Spike 229: inherited first-layer dictionary on real data (F2a). See SPIKE_229_REPORT.md."""
import json, pathlib, sys
import numpy as np
from experiments import spike36 as S36
from experiments import spike101 as S101

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike229_raw"
OUT = ROOT / "experiments" / "results" / "spike229.json"
n, K, m = 6, 64, 8


def train(TK, seeds, lr, out_scale, seed, init=None):
    """Spike 36's trainer (tanh), with an optional first-layer init(B, rng) -> (W1, b1) drawn after the default init."""
    XS = (2 * S36.pts(n) - 1).astype(np.float32)
    Y = np.array([[(f >> x) & 1 for x in range(K)] for f, _ in TK for _ in range(seeds)], dtype=np.float32)
    C = np.array([[(c >> x) & 1 for x in range(K)] for _, c in TK for _ in range(seeds)], dtype=np.float32)
    B = len(Y); rng = np.random.default_rng(seed)
    p = {"W1": rng.normal(0, 0.5, (B, m, n)).astype(np.float32), "b1": rng.normal(0, 0.5, (B, m)).astype(np.float32),
         "W2": rng.normal(0, out_scale, (B, m)).astype(np.float32), "b2": np.zeros(B, np.float32)}
    if init is not None:
        p["W1"], p["b1"] = init(B)
    mo = {k: np.zeros_like(v) for k, v in p.items()}; ve = {k: np.zeros_like(x) for k, x in p.items()}
    for t in range(1, 3001):
        pre = np.einsum("bhn,xn->bxh", p["W1"], XS) + p["b1"][:, None, :]
        h = np.tanh(pre); d = 1 - h * h; z = np.einsum("bxh,bh->bx", h, p["W2"]) + p["b2"][:, None]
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
    return out, fit, p


def pool():
    cache = RAW / "pool.json"
    if cache.exists():
        return np.array(json.loads(cache.read_text()), np.float32)
    fs = list(dict.fromkeys(f for f, _ in S36.tasks(6)))
    TK = [(f, (1 << K) - 1) for f in fs]
    out, fit, p = train(TK, 4, 0.03, 0.5, 22_900)
    U = np.concatenate([p["W1"], p["b1"][:, :, None]], 2)[fit].reshape(-1, n + 1)
    RAW.mkdir(parents=True, exist_ok=True); cache.write_text(json.dumps(U.round(5).tolist()))
    print("pool functions", len(fs), "fit", float(fit.mean()), "units", len(U), "mean norm", float(np.linalg.norm(U, axis=1).mean()), flush=True)
    return U


def run(ds):
    U = pool(); di = S101.DATASETS.index(ds)
    TK = [(t["f"], t["care"]) for t in S101.tasks()[ds]]
    res = {}
    for arm in ("R", "I", "M"):
        r2 = np.random.default_rng(22_901 + di)
        def init(B, arm=arm, r2=r2):
            idx = r2.integers(0, len(U), (B, m)); V = U[idx]
            if arm == "M":
                G = r2.normal(0, 1, V.shape).astype(np.float32)
                V = G / np.linalg.norm(G, axis=2, keepdims=True) * np.linalg.norm(V, axis=2, keepdims=True)
            return V[:, :, :n].astype(np.float32).copy(), V[:, :, n].astype(np.float32).copy()
        out, fit, _ = train(TK, S101.SEEDS, 0.03, 0.5, 10_170 + di, None if arm == "R" else init)
        res[arm] = {"out": out.astype(int).tolist(), "fit": fit.tolist()}
        print(ds, arm, "fit", float(fit.mean()), flush=True)
    RAW.mkdir(parents=True, exist_ok=True); (RAW / f"{ds}.json").write_text(json.dumps(res))


def acc_per_split(T, A):
    out = np.array(A["out"], bool); fit = np.array(A["fit"], bool); S = S101.SEEDS; c, t = [], []
    for i, tk in enumerate(T):
        h = np.array([(tk["held"] >> x) & 1 for x in range(K)], bool)
        tr = np.array([(tk["f"] >> x) & 1 for x in range(K)], bool)[h]
        rows = [out[i * S + j][h] == tr for j in range(S) if fit[i * S + j]]
        c.append(int(np.sum(rows))); t.append(int(np.size(rows)))
    return np.array(c, float), np.array(t, float)


def verdict(d, hb, need_h, need_b, ok):
    if not ok:
        return "NO VERDICT"
    if sum(x >= hb for x in d) >= need_h:
        return "HELD"
    if sum(x <= 0 for x in d) >= need_b:
        return "BROKEN"
    return "NEITHER"


def analyse():
    T = S101.tasks(); res = {"datasets": {}}; ok = True; rng = np.random.default_rng(22_902); boots = []
    for ds in S101.DATASETS:
        A = json.loads((RAW / f"{ds}.json").read_text())
        old = np.array(json.loads((S101.RAW / f"nets_{ds}.json").read_text())["out"], bool)
        repro = float((np.array(A["R"]["out"], bool) == old).all(1).mean())
        st = {a: acc_per_split(T[ds], A[a]) for a in "RIM"}
        acc = {a: float(st[a][0].sum() / st[a][1].sum()) for a in "RIM"}
        fits = {a: float(np.mean(A[a]["fit"])) for a in "RIM"}
        ok &= repro >= 0.99 and min(fits.values()) >= 0.9
        idx = rng.integers(0, len(T[ds]), (2000, len(T[ds])))
        boots.append(st["I"][0][idx].sum(1) / st["I"][1][idx].sum(1) - st["R"][0][idx].sum(1) / st["R"][1][idx].sum(1))
        res["datasets"][ds] = {"acc": acc, "fit": fits, "repro_R": repro, "d_IR": acc["I"] - acc["R"], "d_IM": acc["I"] - acc["M"]}
        print(ds, json.dumps(res["datasets"][ds]), flush=True)
    D = list(res["datasets"].values()); dIR = [d["d_IR"] for d in D]; dIM = [d["d_IM"] for d in D]
    pooled = np.mean(boots, 0); lo, hi = np.percentile(pooled, [2.5, 97.5]); mean = float(np.mean(dIR))
    v3 = "NO VERDICT" if not ok else ("HELD" if mean >= 0.01 and lo > 0 else "BROKEN" if hi <= 0 else "NEITHER")
    res["pooled_d_IR"] = mean; res["pooled_ci"] = [float(lo), float(hi)]; res["guards_ok"] = bool(ok)
    res["verdicts"] = {"H229.1": verdict(dIR, 0.01, 4, 3, ok), "H229.2": verdict(dIM, 0.01, 4, 3, ok), "H229.3": v3}
    print(json.dumps({k: res[k] for k in ("pooled_d_IR", "pooled_ci", "guards_ok", "verdicts")}, indent=1))
    OUT.write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "pool":
        pool()
    elif cmd == "run":
        run(sys.argv[2])
    elif cmd == "analyse":
        analyse()
