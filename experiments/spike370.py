"""Spike 370 (pre-registered in SPIKE_370_REPORT.md): margin-conditioned prior, zero fitted constants.
  python -m experiments.spike370 nets | sample PART (0..3, run in parallel) | analyse
"""
from __future__ import annotations

import inspect
import json
import pathlib
import sys

import numpy as np

from cerp import loglin
from experiments import spike36 as S36, spike139 as S139, spike354 as S354

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike370_raw"
OUT = ROOT / "experiments" / "results" / "spike370.json"
n, K, M, SEEDS, REF = 4, 16, 8, 40, 20
LAM = (0.0, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5)
PARTS, NTOT, CHUNK = 4, 300_000_000, 100_000
XS = (2 * S36.pts(n) - 1).astype(np.float32)
PW = (1 << np.arange(K)).astype(np.int64)


def tasks():
    return [(f, c) for f, c, _ in json.loads((S139.RAW / "runs.json").read_text())["tasks"]]


def norms(W1, b1, W2, b2):
    return ((np.abs(W2) * (np.abs(W1).sum(2) + np.abs(b1))).sum(1) + np.abs(b2),
            (W1 ** 2).sum((1, 2)) + (b1 ** 2).sum(1) + (W2 ** 2).sum(1) + b2 ** 2)


def nets():
    RAW.mkdir(parents=True, exist_ok=True); TK = tasks()
    src = inspect.getsource(S36.train); assert src.count("return out, fit") == 1
    ns = dict(S36.__dict__); exec(src.replace("return out, fit", "return out, fit, p"), ns)
    out, fit, p = ns["train"](n, TK, "tanh", SEEDS, M, 0.03, 0.5, 37_000)
    z = np.einsum("bxh,bh->bx", np.tanh(np.einsum("bhn,xn->bxh", p["W1"], XS) + p["b1"][:, None]), p["W2"]) + p["b2"][:, None]
    C = np.array([[(c >> x) & 1 for x in range(K)] for _, c in TK for _ in range(SEEDS)], bool)
    mg = np.where(C, np.abs(z), np.inf).min(1); pn, l2 = norms(p["W1"], p["b1"], p["W2"], p["b2"])
    np.savez_compressed(RAW / "nets.npz", F=S139.bits(out), fit=fit, pn=mg / pn, l2=mg / l2); print("fit", fit.mean())


def med():
    D = np.load(RAW / "nets.npz"); f = D["fit"].reshape(-1, SEEDS)[:, :REF]
    return {k: np.array([np.median(a[b]) for a, b in zip(D[k].reshape(-1, SEEDS)[:, :REF], f)]) for k in ("pn", "l2")}


def sample(part):
    TK = tasks(); m = med(); rng = np.random.default_rng(37_100 + part); cnt = np.zeros((2, len(LAM), len(TK), 16), np.int64)
    masks = np.array([c for _, c in TK]); seen = np.array([[(c >> x) & 1 for x in range(K)] for _, c in TK], bool)
    held = [np.flatnonzero(~s) for s in seen]; tgt = np.array([f & c for f, c in TK]); lam = np.array(LAM)
    for _ in range(NTOT // PARTS // CHUNK):
        W1 = rng.normal(0, 0.5, (CHUNK, M, n)).astype(np.float32); b1 = rng.normal(0, 0.5, (CHUNK, M)).astype(np.float32)
        W2 = rng.normal(0, 0.5, (CHUNK, M)).astype(np.float32)
        z = np.einsum("bhx,bh->bx", np.tanh(W1 @ XS.T + b1[:, :, None]), W2); s = z >= 0; code = s @ PW; az = np.abs(z)
        pn, l2 = norms(W1, b1, W2, 0.0)
        for t in range(len(TK)):
            i = np.flatnonzero((code & masks[t]) == tgt[t])
            if not len(i):
                continue
            mg = az[i][:, seen[t]].min(1); c = s[i][:, held[t]] @ (1 << np.arange(4))
            for q, nm, key in ((0, pn, "pn"), (1, l2, "l2")):
                r = mg / nm[i] / m[key][t]
                for j, l in enumerate(lam):
                    cnt[q, j, t] += np.bincount(c[r >= l], minlength=16)
    np.save(RAW / f"counts_{part}.npy", cnt); print(part, cnt[0, :, :].sum((1, 2)) / len(TK), flush=True)


def analyse():
    cnt = sum(np.load(RAW / f"counts_{p}.npy") for p in range(PARTS)); D = np.load(RAW / "nets.npz")
    F = D["F"].reshape(-1, SEEDS)[:, REF:]; fit = D["fit"].reshape(-1, SEEDS)[:, REF:]; TK = tasks(); base = S354.rows_for(8); m = med()
    rows = []
    for r in base:
        t = r["task"]; held = [x for x in range(K) if not (TK[t][1] >> x) & 1]
        ix = np.array([sum(((c["g"] >> x) & 1) << a for a, x in enumerate(held)) for c in r["comps"]])
        g = np.array([c["g"] for c in r["comps"]]); nn = np.array([((F[t] == h) & fit[t]).sum() for h in g], float); assert nn.sum() == fit[t].sum()
        rows.append((r, ix, nn))
    N = sum(nn.sum() for _, _, nn in rows)
    def lp(q, j, r, ix):
        a = cnt[q, j, r["task"]][ix] + 1.0; return np.log(a / a.sum())
    pertask = {q: np.array([[nn @ lp(q, j, r, ix) for r, ix, nn in rows] for j in range(len(LAM))]) for q in (0, 1)}
    ll = {nm: (pertask[q].sum(1) / N).tolist() for q, nm in ((0, "pn"), (1, "l2"))}
    def law(j):
        R = []
        for r, ix, nn in rows:
            v = lp(0, j, r, ix); R.append({"task": r["task"], "nets": nn.tolist(), "comps": [dict(c, lp=float(a)) for c, a in zip(r["comps"], v)]})
        return S354.heldout(R, "TV"), S354.heldout(R, "T"), [float(x) for x in loglin.fit(S354.groups(R, "TV"), 4)[0]]
    i1 = LAM.index(1.0); L0, T0, th0 = law(0); L1, T1, th1 = law(i1)
    boot = np.random.default_rng(0); w = np.array([nn.sum() for _, _, nn in rows]); d = pertask[0][i1] - pertask[0][0]
    bs = [d[k].sum() / w[k].sum() for k in (boot.integers(0, len(w), len(w)) for _ in range(2000))]
    d1 = ll["pn"][i1] - ll["pn"][0]; d2 = L0 - ll["pn"][i1]; ratio = th1[3] / th0[3]; best = LAM[int(np.argmax(ll["pn"]))]
    v = lambda good, bad: "HELD" if good else ("BROKEN" if bad else "NEITHER")
    res = {"runs": float(N), "lam": LAM, "ll": ll, "survivors_per_task_mean": {nm: cnt[q].sum(2).mean(1).tolist() for q, nm in ((0, "pn"), (1, "l2"))},
           "survivors_per_task_min": {nm: cnt[q].sum(2).min(1).tolist() for q, nm in ((0, "pn"), (1, "l2"))},
           "median_margin": {k: float(np.median(a)) for k, a in m.items()}, "law_heldout_prior": L0, "tempered_prior": T0, "theta_prior": th0,
           "law_heldout_margin": L1, "tempered_margin": T1, "theta_margin": th1, "d1": d1, "d1_ci": np.percentile(bs, [2.5, 97.5]).tolist(),
           "d2": d2, "theta_nv_ratio": ratio, "best_lambda": best,
           "verdicts": {"H370.1": v(d1 >= 0.05, d1 <= 0), "H370.2": v(d2 <= 0.05, d2 > 0.10),
                        "H370.3": v(ratio <= 0.5, ratio >= 1), "H370.4": v(0.75 <= best <= 1.25, best <= 0.25)}}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    a = sys.argv[1]
    sample(int(sys.argv[2])) if a == "sample" else {"nets": nets, "analyse": analyse}[a]()
