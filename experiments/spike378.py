"""Spike 378 (pre-registered).  python -m experiments.spike378 nets ARM | analyse"""
import json, sys
import numpy as np
from experiments import msmc as S, spike36 as S36, spike139 as S139, spike375 as S375, spike376 as S376
from experiments.spike369 import tasks as T369
RAW = S.RES / "spike378_raw"; OUT = S.RES / "spike378.json"; SEEDS, n, K, M, STEPS = 20, 4, 16, 16, 3000
A, B_, R0, R1, CONST = 3.1956, 0.6487, 1.198, 0.988, 3.2557       # beta = exp(A) * mu^B_, frozen from Spike 376's 26 distinct cells
D = dict(opt="gd", lr=1.0, wd=0., s1=.5, s2=.5, eps=0., sq=False)
ARMS = {"smooth_0.2": dict(eps=.2), "smooth_0.05": dict(eps=.05), "smooth_0.01": dict(eps=.01), "squared": dict(sq=True, lr=.1), "gd_init_0.25": dict(s1=.25), "gd_init_1.0": dict(s1=1.), "gd_out_2.0": dict(s2=2.),
        "adam_wd_0.1": dict(opt="adam", lr=.03, wd=.1), "adam_wd_0.3": dict(opt="adam", lr=.03, wd=.3), "adam_lr_0.003": dict(opt="adam", lr=.003, wd=.03)}

def tasks():
    hi = S139.table(); old = {t[0] for t in json.loads((S139.RAW / "runs.json").read_text())["tasks"]} | {t[2] for t in T369()[0]} | {t[0] for t in S375.tasks()} | {t[0] for t in S376.tasks()}; rng = np.random.default_rng(37_800); out = []
    for cost in (3, 4):
        for f in rng.choice(np.array([f for f in np.flatnonzero(hi == cost) if int(f) not in old]), 100, replace=False): out.append((int(f), int(sum(1 << int(x) for x in rng.permutation(16)[:12]))))
    return out

def nets(arm):
    RAW.mkdir(exist_ok=True); o = D | ARMS[arm]; TK = tasks(); XS = (2 * S36.pts(n) - 1).astype(np.float32); lr = np.float32(o["lr"])
    Y = np.array([[(f >> x) & 1 for x in range(K)] for f, _ in TK for _ in range(SEEDS)], np.float32); C = np.array([[(c >> x) & 1 for x in range(K)] for _, c in TK for _ in range(SEEDS)], np.float32); Cn = C / C.sum(1, keepdims=True); Q = Y * (1 - o["eps"]) + o["eps"] / 2
    B = len(Y); rng = np.random.default_rng(37_810 + list(ARMS).index(arm)); nr = lambda s, *z: rng.normal(0, s, z).astype(np.float32); p = {"W1": nr(o["s1"], B, M, n), "b1": nr(o["s1"], B, M), "W2": nr(o["s2"], B, M), "b2": np.zeros(B, np.float32)}
    mo = {k: np.zeros_like(v) for k, v in p.items()}; ve = {k: np.zeros_like(v) for k, v in p.items()}
    def fwd(): h = np.tanh(np.matmul(p["W1"], XS.T) + p["b1"][:, :, None]); return h, np.matmul(p["W2"][:, None], h)[:, 0] + p["b2"][:, None]
    for t in range(1, STEPS + 1):
        h, z = fwd(); dz = ((z - (2 * Y - 1)) if o["sq"] else (1 / (1 + np.exp(-np.clip(z, -60, 60))) - Q)) * Cn; dh = p["W2"][:, :, None] * (1 - h * h) * dz[:, None]
        g = {"W2": np.matmul(h, dz[:, :, None])[:, :, 0], "b2": dz.sum(1), "W1": np.matmul(dh, XS), "b1": dh.sum(2)}
        for k in p:
            if o["opt"] == "gd": p[k] = p[k] - lr * g[k]; continue
            mo[k] = .9 * mo[k] + .1 * g[k]; ve[k] = .999 * ve[k] + .001 * g[k] ** 2; p[k] = (p[k] - lr * (mo[k] / (1 - .9 ** t)) / (np.sqrt(ve[k] / (1 - .999 ** t)) + 1e-8) - lr * o["wd"] * p[k]).astype(np.float32)
    _, z = fwd(); u = z >= 0; fit = ((u == Y.astype(bool)) | (C == 0)).all(1) & np.isfinite(z).all(1); np.savez_compressed(RAW / f"{arm}.npz", ix=S.comp_index(n, TK, SEEDS, u), fit=fit, norm=S.net_margin(n, TK, SEEDS, p), mean=((2 * Y - 1) * z * Cn).sum(1)); print(arm, "fit", round(float(fit.mean()), 4), flush=True)

def analyse():
    from scipy.stats import spearmanr
    PN = S.pn4(); pn = np.array([PN[g] for g in S.comps(4, tasks())]); X = {}; r = np.random.default_rng(0); I = [r.integers(0, 200, 200) for _ in range(300)]
    for a in ARMS:
        z = np.load(RAW / f"{a}.npz"); f = z["fit"]
        if f.mean() < .5: X[a] = dict(fit=float(f.mean()), excluded=True); continue
        W = S.counts(z["ix"], f, SEEDS, slice(None), 16); b = S.beta_fit(W, -pn)[0]; mu, m = float(np.median(z["norm"][f])), float(np.median(z["mean"][f])); p, q = float(np.exp(A) * mu ** B_), float(R0 + R1 * np.log(m)); ll = lambda b: float((W * S.lsm(-b * pn)).sum() / W.sum())
        X[a] = dict(fit=float(f.mean()), beta=b, ci=np.percentile([S.beta_fit(W[j], -pn[j])[0] for j in I], [2.5, 97.5]).tolist(), m_norm=mu, m_mean=m, pred=p, pred_raw=q, err=abs(p - b) / b, err_raw=abs(q - b) / b, err_const=abs(CONST - b) / b, ll_refit=ll(b), ll_pred=ll(p), ll_const=ll(CONST))
    U = [x for x in X.values() if "beta" in x]; e, er, ec = ([x[k] for x in U] for k in ("err", "err_raw", "err_const")); rho = float(spearmanr([x["m_norm"] for x in U], [x["beta"] for x in U])[0]); V = lambda a, b: "HELD" if a else "BROKEN" if b else "NEITHER"; gate = len(U) >= 7; v = lambda a, b: V(a, b) if gate else "NEITHER"
    res = dict(cells=X, gate=gate, max_err=max(e), mean_err=float(np.mean(e)), mean_err_raw=float(np.mean(er)), mean_err_constant=float(np.mean(ec)), spearman=rho, verdicts={"H378.1": v(max(e) <= .10, max(e) > .25), "H378.2": v(np.mean(e) <= .5 * np.mean(ec), np.mean(e) >= np.mean(ec)), "H378.3": v(np.mean(e) <= .5 * np.mean(er), np.mean(e) >= np.mean(er)), "H378.4": v(rho >= .8, rho <= .4)})
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))

if __name__ == "__main__":
    nets(sys.argv[2]) if sys.argv[1] == "nets" else analyse()
