"""Shared tools for Spikes 372-374: subset simulation of the margin-conditioned initialisation prior (generalises Spike 371's
sampler to any n and any absolute margin targets), nets with weights, and class-averaged path norm at n = 4."""
from __future__ import annotations

import inspect
import itertools
import json
import pathlib

import numpy as np

from experiments import spike36 as S36

ROOT = pathlib.Path(__file__).resolve().parent.parent
RES = ROOT / "experiments" / "results"
M = 8


def smc(n, TK, tg, seed, NP=4000, moves=15, keep=5, maxlev=200):
    """TK: [(f, care mask)], all with the same number of held cells.  tg: (T, L) increasing signed normalised margins.
    Returns counts (L, T, 2^held) and log prior probability (L, T)."""
    K = 1 << n; D = M * n + 2 * M; T, L = tg.shape; rng = np.random.default_rng(seed); XT = (2 * S36.pts(n) - 1).astype(np.float32).T
    sg = np.array([[2 * ((f >> x) & 1) - 1 for x in range(K)] for f, _ in TK], np.float32)
    seen = np.array([[(c >> x) & 1 for x in range(K)] for _, c in TK], bool); hd = np.array([np.flatnonzero(~s) for s in seen]); H = hd.shape[1]
    big = np.where(seen, 0, np.float32(1e9)).astype(np.float32)[:, None]; sgb = sg[:, None]

    def ev(w):
        q = w.reshape(-1, D); W1 = q[:, :M * n].reshape(-1, M, n); b1 = q[:, M * n:M * n + M]; W2 = q[:, M * n + M:]
        z = np.matmul(W2[:, None], np.tanh(np.matmul(W1, XT) + b1[:, :, None]))[:, 0].reshape(T, -1, K)
        pn = (np.abs(W2) * (np.abs(W1).sum(2) + np.abs(b1))).sum(1).reshape(T, -1)
        return (z * sgb + big).min(2) / pn, (np.take_along_axis(z, hd[:, None], 2) >= 0) @ (1 << np.arange(H))
    w = rng.normal(0, 0.5, (T, NP, D)).astype(np.float32); mu, c = ev(w); beta = np.full(T, 0.5); ptr = np.zeros(T, int)
    logp = np.zeros(T); cnt = np.zeros((L, T, 1 << H)); lp1 = np.full((L, T), np.nan)
    for _ in range(maxlev):
        act = ptr < L
        if not act.any():
            break
        goal = tg[np.arange(T), np.minimum(ptr, L - 1)]; lev = np.where(act, np.minimum(np.median(mu, 1), goal), goal)
        hit = act & (lev >= goal); al = mu >= lev[:, None]; logp += np.where(act, np.log(np.maximum(al.mean(1), 1e-12)), 0)
        idx = np.stack([rng.choice(np.flatnonzero(a), NP) if a.any() else np.arange(NP) for a in al])
        w = np.take_along_axis(w, idx[:, :, None], 1); mu = np.take_along_axis(mu, idx, 1); c = np.take_along_axis(c, idx, 1)
        for s in range(moves):
            b = beta[:, None, None].astype(np.float32)
            v = np.sqrt(1 - b * b) * w + b * 0.5 * rng.standard_normal(w.shape, dtype=np.float32); mv, cv = ev(v); a = mv >= lev[:, None]
            w[a] = v[a]; mu = np.where(a, mv, mu); c = np.where(a, cv, c); beta = np.clip(beta * np.exp(0.5 * (a.mean(1) - 0.3)), 0.005, 0.95)
            if s >= moves - keep:
                for t in np.flatnonzero(hit):
                    cnt[ptr[t], t] += np.bincount(c[t], minlength=1 << H)
        lp1[ptr[hit], np.flatnonzero(hit)] = logp[hit]; ptr = ptr + hit
    return cnt, lp1


def net_margin(n, TK, seeds, p):
    K = 1 << n; X = (2 * S36.pts(n) - 1).astype(np.float32)
    z = np.einsum("bxh,bh->bx", np.tanh(np.einsum("bhn,xn->bxh", p["W1"], X) + p["b1"][:, None]), p["W2"]) + p["b2"][:, None]
    C = np.array([[(c >> x) & 1 for x in range(K)] for _, c in TK for _ in range(seeds)], bool)
    pn = (np.abs(p["W2"]) * (np.abs(p["W1"]).sum(2) + np.abs(p["b1"]))).sum(1) + np.abs(p["b2"])
    return np.where(C, np.abs(z), np.inf).min(1) / pn


def train_w(n, TK, seeds, seed):
    """S36.train (Spike 139's recipe), also returning each net's normalised seen margin and held-out completion index."""
    src = inspect.getsource(S36.train); assert src.count("return out, fit") == 1
    ns = dict(S36.__dict__); exec(src.replace("return out, fit", "return out, fit, p"), ns)
    out, fit, p = ns["train"](n, TK, "tanh", seeds, M, 0.03, 0.5, seed)
    return comp_index(n, TK, seeds, out), fit, net_margin(n, TK, seeds, p)


def comp_index(n, TK, seeds, out):
    held = [[x for x in range(1 << n) if not (c >> x) & 1] for _, c in TK]
    return np.array([sum(int(out[i][x]) << a for a, x in enumerate(held[i // seeds])) for i in range(len(out))])


def task_median(mu, fit, seeds, ref):
    a, f = mu.reshape(-1, seeds)[:, :ref], fit.reshape(-1, seeds)[:, :ref]
    return np.array([np.median(x[g]) for x, g in zip(a, f)])


def counts(ix, fit, seeds, sel, size):
    a, f = ix.reshape(-1, seeds)[:, sel], fit.reshape(-1, seeds)[:, sel]
    return np.array([np.bincount(x[g], minlength=size) for x, g in zip(a, f)], float)


def smooth(c, tot=1000.0):
    p = c / np.maximum(c.sum(-1, keepdims=True), 1) * tot + 1; return np.log(p / p.sum(-1, keepdims=True))


def lsm(s):
    m = s.max(-1, keepdims=True); return s - m - np.log(np.exp(s - m).sum(-1, keepdims=True))


def comps(n, TK):
    out = []
    for f, c in TK:
        h = [x for x in range(1 << n) if not (c >> x) & 1]; out.append([(f & c) | sum(1 << x for a, x in enumerate(h) if (i >> a) & 1) for i in range(1 << len(h))])
    return out


def pn4():
    """Path norm for all 65,536 functions: the mean of Spike 217's LP values over each input-permutation/negation/complement class."""
    fp = RES / "pn4_class.npy"
    if fp.exists():
        return np.load(fp)
    from experiments import spike155 as S155
    P = S36.pts(4); code = {tuple(p): i for i, p in enumerate(P)}; F = np.arange(1 << 16); B = (F[:, None] >> np.arange(16)) & 1; can = F.copy()
    for pm in itertools.permutations(range(4)):
        for ng in range(16):
            t = [code[tuple(P[x][pm[i]] ^ ((ng >> i) & 1) for i in range(4))] for x in range(16)]; g = (B[:, t] << np.arange(16)).sum(1)
            can = np.minimum(can, np.minimum(g, 65535 - g))
    d = {}
    for k, v in json.loads((RES / "spike217_raw" / "pn.json").read_text()).items():
        d.setdefault(int(can[int(k)]), []).append(v)
    Phi, cost = S155.dictionary(2000)
    for k in set(can.tolist()) - set(d):
        d[k] = [S155.lp_predict(k, 65535, Phi, cost)[1]]
    out = np.array([np.mean(d[int(k)]) for k in can]); np.save(fp, out); return out


def boot(d, w, B=2000):
    r = np.random.default_rng(0); return np.percentile([d[k].sum() / w[k].sum() for k in (r.integers(0, len(w), len(w)) for _ in range(B))], [2.5, 97.5]).tolist()


def beta_fit(W, X):
    from cerp import loglin
    return [float(b) for b in loglin.fit([(w, x if x.ndim == 2 else x[:, None]) for w, x in zip(W, X)], X[0].shape[1] if X[0].ndim == 2 else 1)[0]]


def agree(W, S, bits):
    s = 0.0
    for w, q in zip(W, S):
        p = np.exp(q - q.max()); s += w @ (bits == (p @ bits / p.sum() > 0.5)).mean(1)
    return float(s / W.sum())
