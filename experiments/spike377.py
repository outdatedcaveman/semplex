"""Spike 377 (pre-registered).  python -m experiments.spike377 nets | pn PART (0..3) | smc PART REP | analyse"""
import json, sys
import numpy as np
from experiments import msmc as S, spike36 as S36, spike46 as S46, spike218 as S218
from cerp import bounds, kernel_bounds
RAW = S.RES / "spike377_raw"; OUT = S.RES / "spike377.json"; n, K, NT, SEEDS, BETA = 6, 64, 30, 20, 3.2557; DOSES = (2, 5, 8); P = S36.pts(n)

def tasks():
    """30 targets from Spike 46's generator (new seed, none shared); 58 seen; first d of a fixed random order of 8 seen cells flipped.  Returns [(f_train, care, f_clean)], grouped by dose."""
    old = {t["f_truth"] for t in S46.tasks()["d0"]}; rng = np.random.default_rng(37_700); base = []
    while len(base) < NT:
        W = rng.integers(-3, 4, (2, n)); b = rng.integers(-6, 7, 2); h = (P @ W.T + b >= 0).astype(int); y = (h @ rng.integers(-2, 3, 2) + int(rng.integers(-2, 3)) >= 0)
        if not .25 * K <= y.sum() <= .75 * K: continue
        f = S46.bits(y); c = bounds.not_threshold_cert(n, f)
        if f in old or any(f == t[0] for t in base) or not (c and kernel_bounds.check_not_threshold(n, f, c["pos"], c["neg"]).ok): continue
        s = rng.permutation(K)[:58]; base.append((f, sum(1 << int(x) for x in s), [int(x) for x in s[:8]]))
    return [(f ^ sum(1 << x for x in o[:d]), c, f) for d in DOSES for f, c, o in base]

def nets():
    RAW.mkdir(exist_ok=True); ix, fit, mu = S.train_w(n, [t[:2] for t in tasks()], SEEDS, 37_710); np.savez(RAW / "nets.npz", ix=ix, fit=fit, mu=mu); print("fit", fit.reshape(3, -1).mean(1))

def pn(part):
    Phi, cost = S218.dictionary(); gs = sorted({g for r in S.comps(n, [t[:2] for t in tasks()]) for g in r})[part::4]; fp = RAW / f"pn_{part}.json"; D = json.loads(fp.read_text()) if fp.exists() else {}
    for i, g in enumerate(gs):
        if str(g) not in D: D[str(g)] = S218.pathnorm(g, Phi, cost)
        if i % 100 == 0: fp.write_text(json.dumps(D)); print(part, i, len(gs), flush=True)
    fp.write_text(json.dumps(D)); print(part, "done")

def smc(part, rep):
    ts = np.arange(3 * NT)[part::4]; c, l = S.smc(n, [tasks()[t][:2] for t in ts], np.zeros((len(ts), 1)), 37_750 + 10 * rep + part, NP=2000, maxlev=600); np.savez(RAW / f"smc_{rep}_{part}.npz", ts=ts, cnt=c[0], logp=l[0]); print("smc", rep, part, "done", flush=True)

def analyse():
    TK = tasks(); c = np.zeros((2, 90, 64)); lp = np.full((2, 90), np.nan); D = {}
    for r in (0, 1):
        for q in range(4): z = np.load(RAW / f"smc_{r}_{q}.npz"); c[r, z["ts"]] = z["cnt"]; lp[r, z["ts"]] = z["logp"]
    for q in range(4): D.update({int(k): v for k, v in json.loads((RAW / f"pn_{q}.json").read_text()).items()})
    CP = S.comps(n, [t[:2] for t in TK]); raw = np.array([[np.nan if D[g] is None else D[g] for g in r] for r in CP]); pn = np.where(np.isnan(raw), np.nanmax(raw, 1, keepdims=True) + 1, raw)
    z = np.load(RAW / "nets.npz"); W = S.counts(z["ix"], z["fit"], SEEDS, slice(None), 64); bits = ((np.arange(64)[:, None] >> np.arange(6)) & 1).astype(bool); Q = S.lsm(-BETA * pn); tot = c.sum(0); L = S.smooth(c.sum(0)); got = (c.sum(2) > 0).all(0); I = (c.sum(2) > 0)
    th = np.array([[(t[2] >> x) & 1 for x in range(K) if not (t[1] >> x) & 1] for t in TK], bool); acc = np.stack([(bits == h).mean(1) for h in th]); res = {"doses": {}}
    half = np.array([S.counts(z["ix"], z["fit"], SEEDS, s, 64) for s in (slice(0, 10), slice(10, 20))]); sd = np.log((half[0] + .125) / (half[0] + .125).sum(1, keepdims=True))
    for i, d in enumerate(DOSES):
        s = np.arange(30 * i, 30 * i + 30); g = s[got[s]]; w = W[s]; N = w.sum(); ll = lambda q, j: float((W[j] * q[j]).sum() / W[j].sum()); e = np.exp(Q[s]); b = S.beta_fit(w, -pn[s])[0]; tv = float(.5 * np.abs(c[0, g] / c[0, g].sum(1, keepdims=True) - c[1, g] / c[1, g].sum(1, keepdims=True)).sum(1).mean()) if len(g) else None
        ker = [S218.kernel_completion(TK[t][0], TK[t][1]) for t in s]; kb = np.array([[k[x] for x in sorted(k)] for k in ker], bool); ka = float(sum(a @ (bits == k).mean(1) for a, k in zip(w, kb)) / N); w1 = w.sum(1, keepdims=True)
        res["doses"][d] = dict(fit=float(z["fit"].reshape(3, -1)[i].mean()), lp_fail=int(np.isnan(raw[s]).sum()), pn_median=float(np.median(pn[s].min(1))), prior_reached=len(g), prior_tv=tv, agree_law=S.agree(w, Q[s], bits), agree_law_on_reached=S.agree(W[g], Q[g], bits) if len(g) else None, agree_prior=S.agree(W[g], L[g], bits) if len(g) else None, agree_seeds=S.agree(half[1][s], sd[s], bits), agree_kernel=ka,
            ll_law=ll(Q, s), ll_law_on_reached=ll(Q, g) if len(g) else None, ll_prior=ll(L, g) if len(g) else None, ll_uniform=float(-np.log(64)), beta_refit=b, beta_ratio=b / BETA, acc_nets=float((w * acc[s]).sum() / N), acc_law=float((w1 * e * acc[s]).sum() / N), acc_kernel=float((w1[:, 0] * (kb == th[s]).mean(1)).sum() / N), log_prob=float(np.nanmedian(lp[:, s])) if I[:, s].any() else None)
    X = list(res["doses"].values()); gate = all(x["prior_reached"] >= 24 for x in X); V = lambda a, b: "HELD" if a else "BROKEN" if b else "NEITHER"; A = [x["agree_law"] for x in X]; r = [x["beta_ratio"] for x in X]; da = [abs(x["acc_law"] - x["acc_nets"]) for x in X]; G = [x["agree_law_on_reached"] - x["agree_prior"] for x in X] if gate else None
    res.update(gate_prior=gate, gain_over_prior=G, verdicts={"H377.1": V(min(A) >= .85, min(A) < .75), "H377.2": V(min(G) >= .05, min(G) <= 0) if gate else "NEITHER", "H377.3": V(min(r) >= .8 and max(r) <= 1.25, min(r) < .6 or max(r) > 1 / .6), "H377.4": V(max(da) <= .03, max(da) > .08)}); OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))

if __name__ == "__main__":
    {"nets": nets, "pn": lambda: pn(int(sys.argv[2])), "smc": lambda: smc(int(sys.argv[2]), int(sys.argv[3])), "analyse": analyse}[sys.argv[1]]()
