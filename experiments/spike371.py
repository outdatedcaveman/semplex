"""Spike 371 (pre-registered in SPIKE_371_REPORT.md): margin-conditioned prior by subset simulation.
  python -m experiments.spike371 nets | smc PART REP (PART 0..3, REP 0..1) | valid PART | analyse
"""
from __future__ import annotations

import inspect
import json
import sys

import numpy as np

from cerp import loglin
from experiments import spike36 as S36, spike139 as S139, spike354 as S354, spike370 as S370
from experiments.spike370 import K, M, REF, ROOT, SEEDS, XS, n, norms, tasks

RAW = ROOT / "experiments" / "results" / "spike371_raw"
OUT = ROOT / "experiments" / "results" / "spike371.json"
LAM = (0.25, 0.5, 0.75, 1.0)
NP, MOVES, KEEP, MAXLEV, PARTS = 4000, 15, 5, 80, 4
D = M * n + M + M


def nets():
    RAW.mkdir(parents=True, exist_ok=True); TK = tasks()
    src = inspect.getsource(S36.train); assert src.count("return out, fit") == 1
    ns = dict(S36.__dict__); exec(src.replace("return out, fit", "return out, fit, p"), ns)
    out, fit, p = ns["train"](n, TK, "tanh", SEEDS, M, 0.03, 0.5, 38_000)
    z = np.einsum("bxh,bh->bx", np.tanh(np.einsum("bhn,xn->bxh", p["W1"], XS) + p["b1"][:, None]), p["W2"]) + p["b2"][:, None]
    C = np.array([[(c >> x) & 1 for x in range(K)] for _, c in TK for _ in range(SEEDS)], bool)
    pn, _ = norms(p["W1"], p["b1"], p["W2"], p["b2"])
    np.savez_compressed(RAW / "nets.npz", F=S139.bits(out), fit=fit, pn=np.where(C, np.abs(z), np.inf).min(1) / pn); print("fit", fit.mean())


def margins(path):
    A = np.load(path); f = A["fit"].reshape(-1, SEEDS)[:, :REF]
    return np.array([np.median(a[b]) for a, b in zip(A["pn"].reshape(-1, SEEDS)[:, :REF], f)])


def smc(ts, m, lam, seed):
    TK = [tasks()[t] for t in ts]; T = len(ts); rng = np.random.default_rng(seed)
    sg = np.array([[2 * ((f >> x) & 1) - 1 for x in range(K)] for f, _ in TK], np.float32)
    seen = np.array([[(c >> x) & 1 for x in range(K)] for _, c in TK], bool); hd = np.array([np.flatnonzero(~s) for s in seen])
    big = np.where(seen, 0, np.float32(1e9)).astype(np.float32)

    def ev(w):
        q = w.reshape(-1, D); W1 = q[:, :M * n].reshape(-1, M, n); b1 = q[:, M * n:M * n + M]; W2 = q[:, M * n + M:]
        z = np.matmul(W2[:, None], np.tanh(np.matmul(W1, XS.T) + b1[:, :, None]))[:, 0].reshape(T, -1, K)
        pn = (np.abs(W2) * (np.abs(W1).sum(2) + np.abs(b1))).sum(1).reshape(T, -1)
        c = (np.take_along_axis(z, hd[:, None], 2) >= 0) @ (1 << np.arange(4))
        return ((z * sg[:, None] + big[:, None]).min(2) / pn), c
    w = rng.normal(0, 0.5, (T, NP, D)).astype(np.float32); mu, c = ev(w); beta = np.full(T, 0.5); ptr = np.zeros(T, int)
    logp = np.zeros(T); cnt = np.zeros((len(lam), T, 16)); lp1 = np.full((len(lam), T), np.nan); tg = np.outer(m, lam)
    for _ in range(MAXLEV):
        act = ptr < len(lam)
        if not act.any():
            break
        goal = tg[np.arange(T), np.minimum(ptr, len(lam) - 1)]; lev = np.minimum(np.median(mu, 1), goal); lev = np.where(act, lev, goal)
        hit = act & (lev >= goal); al = mu >= lev[:, None]; logp += np.where(act, np.log(np.maximum(al.mean(1), 1e-12)), 0)
        idx = np.stack([rng.choice(np.flatnonzero(a), NP) if a.any() else np.arange(NP) for a in al])
        w = np.take_along_axis(w, idx[:, :, None], 1); mu = np.take_along_axis(mu, idx, 1); c = np.take_along_axis(c, idx, 1)
        for s in range(MOVES):
            b = beta[:, None, None].astype(np.float32)
            v = np.sqrt(1 - b * b) * w + b * 0.5 * rng.standard_normal(w.shape, dtype=np.float32); mv, cv = ev(v); a = mv >= lev[:, None]
            w[a] = v[a]; mu = np.where(a, mv, mu); c = np.where(a, cv, c); beta = np.clip(beta * np.exp(0.5 * (a.mean(1) - 0.3)), 0.005, 0.95)
            if s >= MOVES - KEEP:
                for t in np.flatnonzero(hit):
                    cnt[ptr[t], t] += np.bincount(c[t], minlength=16)
        for t in np.flatnonzero(hit):
            lp1[ptr[t], t] = logp[t]
        ptr += hit
    return cnt, lp1


def run(part, rep):
    ts = np.arange(200)[part::PARTS]; m = margins(RAW / "nets.npz")[ts]; cnt, lp = smc(ts, m, LAM, 38_100 + 10 * rep + part)
    np.savez(RAW / f"smc_{rep}_{part}.npz", ts=ts, cnt=cnt, logp=lp); print(part, rep, "reached", int((cnt[-1].sum(1) > 0).sum()), "median log p", np.nanmedian(lp, 1), flush=True)


def direct():
    return sum(np.load(S370.RAW / f"counts_{p}.npy") for p in range(4))[0]


def valid(part):
    d = direct()[S370.LAM.index(0.5)]; ts = np.flatnonzero(d.sum(1) >= 500)[part::PARTS]
    cnt, _ = smc(ts, margins(S370.RAW / "nets.npz")[ts], (0.5,), 38_200 + part); np.savez(RAW / f"valid_{part}.npz", ts=ts, cnt=cnt[0], direct=d[ts])


def pr(c):
    return c / np.maximum(c.sum(-1, keepdims=True), 1)


def analyse():
    R = []
    for rep in (0, 1):
        A = np.zeros((len(LAM), 200, 16))
        for p in range(PARTS):
            z = np.load(RAW / f"smc_{rep}_{p}.npz"); A[:, z["ts"]] = z["cnt"]
        R.append(A)
    LP = np.concatenate([np.load(RAW / f"smc_0_{p}.npz")["logp"] for p in range(PARTS)], 1)
    V = [np.load(RAW / f"valid_{p}.npz") for p in range(PARTS)]
    tvv = np.concatenate([0.5 * np.abs(pr(v["cnt"]) - pr(v["direct"])).sum(1) for v in V if len(v["ts"])])
    ok = (R[0][-1].sum(1) > 0) & (R[1][-1].sum(1) > 0); tvr = 0.5 * np.abs(pr(R[0]) - pr(R[1])).sum(2)[:, ok].mean(1)
    P = np.concatenate([pr(direct()[0])[None], (pr(R[0]) + pr(R[1])) / 2]); lp = np.log((1000 * P + 1) / (1000 * P + 1).sum(2, keepdims=True))
    A = np.load(RAW / "nets.npz"); F = A["F"].reshape(-1, SEEDS)[:, REF:]; fit = A["fit"].reshape(-1, SEEDS)[:, REF:]; TK = tasks(); rows = []
    for r in S354.rows_for(8):
        t = r["task"]
        if not ok[t]:
            continue
        held = [x for x in range(K) if not (TK[t][1] >> x) & 1]; ix = np.array([sum(((c["g"] >> x) & 1) << a for a, x in enumerate(held)) for c in r["comps"]])
        rows.append((r, ix, np.array([((F[t] == c["g"]) & fit[t]).sum() for c in r["comps"]], float)))
    w = np.array([nn.sum() for _, _, nn in rows]); L = np.array([[nn @ lp[j, r["task"], ix] for r, ix, nn in rows] for j in range(len(LAM) + 1)])
    ll = (L.sum(1) / w.sum()).tolist()

    def law(j):
        Q = [{"task": r["task"], "nets": nn.tolist(), "comps": [dict(c, lp=float(a)) for c, a in zip(r["comps"], lp[j, r["task"], ix])]} for r, ix, nn in rows]
        return S354.heldout(Q, "TV"), S354.heldout(Q, "T"), [float(x) for x in loglin.fit(S354.groups(Q, "TV"), 4)[0]]
    L0, T0, th0 = law(0); L1, T1, th1 = law(len(LAM)); rng = np.random.default_rng(0)
    bs = [(L[-1] - L[0])[k].sum() / w[k].sum() for k in (rng.integers(0, len(w), len(w)) for _ in range(2000))]
    nv = lambda j: float(np.mean([np.exp(lp[j, r["task"], ix]) @ np.array([c["nv"] for c in r["comps"]]) for r, ix, _ in rows]))
    gate = {"reached": int(ok.sum()), "replicate_tv": tvr.tolist(), "valid_tasks": len(tvv), "valid_tv": float(tvv.mean())}
    gate["ok"] = bool(ok.sum() >= 180 and tvr[-1] <= 0.20 and tvv.mean() <= 0.10)
    d1, d2, ratio = ll[-1] - ll[0], L0 - ll[-1], th1[3] / th0[3]; v = lambda g, b: ("HELD" if g else ("BROKEN" if b else "NEITHER")) if gate["ok"] else "NEITHER"
    res = {"gate": gate, "median_log_prob": np.nanmedian(LP, 1).tolist(), "lam": [0.0, *LAM], "ll": ll, "law_heldout_prior": L0, "tempered_prior": T0, "theta_prior": th0,
           "law_heldout_margin": L1, "tempered_margin": T1, "theta_margin": th1, "d1": d1, "d1_ci": np.percentile(bs, [2.5, 97.5]).tolist(), "d2": d2, "theta_nv_ratio": ratio,
           "mean_nv": {"by_lambda": [nv(j) for j in range(len(LAM) + 1)], "trained": float(np.mean([nn @ np.array([c["nv"] for c in r["comps"]]) / nn.sum() for r, _, nn in rows]))},
           "verdicts": {"H371.1": v(d1 >= 0.05, d1 <= 0), "H371.2": v(d2 <= 0.05, d2 > 0.10), "H371.3": v(ratio <= 0.5, ratio >= 1),
                        "H371.4": v(all(b > a for a, b in zip(ll, ll[1:])), ll[4] < ll[2])}}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    a = sys.argv
    {"nets": nets, "analyse": analyse, "smc": lambda: run(int(a[2]), int(a[3])), "valid": lambda: valid(int(a[2]))}[a[1]]()
