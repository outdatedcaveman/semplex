"""Spike 375 (pre-registered).  python -m experiments.spike375 nets W | smc W PART (0..3) | analyse"""
import json, sys
import numpy as np
from experiments import msmc as S, spike139 as S139
from experiments.spike369 import tasks as T369
RAW = S.RES / "spike375_raw"; OUT = S.RES / "spike375.json"; SEEDS, REF, WID, MINREF = 40, 20, (4, 16, 32), 5

def tasks():
    """200 tasks (100 of threshold cost 3, 100 of cost 4) on functions in neither Spike 139 nor Spike 369."""
    hi = S139.table(); old = {t[0] for t in json.loads((S139.RAW / "runs.json").read_text())["tasks"]} | {t[2] for t in T369()[0]}; rng = np.random.default_rng(37_500); out = []
    for cost in (3, 4):
        for f in rng.choice(np.array([f for f in np.flatnonzero(hi == cost) if int(f) not in old]), 100, replace=False): out.append((int(f), int(sum(1 << int(x) for x in rng.permutation(16)[:12]))))
    return out

def nets(w):
    RAW.mkdir(exist_ok=True); S.M = w; ix, fit, mu = S.train_w(4, tasks(), SEEDS, 37_500 + w); np.savez(RAW / f"nets_{w}.npz", ix=ix, fit=fit, mu=mu); print(w, "fit", fit.mean(), flush=True)

def usable(w):
    z = np.load(RAW / f"nets_{w}.npz"); f = z["fit"].reshape(-1, SEEDS); return z, np.flatnonzero((f[:, :REF].sum(1) >= MINREF) & (f[:, REF:].sum(1) >= 1))

def smc(w, part):
    S.M = w; z, use = usable(w); ts = use[part::4]; TK = [tasks()[t] for t in ts]
    m = np.array([np.median(z["mu"].reshape(-1, SEEDS)[t, :REF][z["fit"].reshape(-1, SEEDS)[t, :REF]]) for t in ts])
    r = [S.smc(4, TK, np.outer(m, [0, .5, 1.]), 37_550 + 100 * w + 10 * j + part, NP=2000, maxlev=400) for j in (0, 1)]
    np.savez(RAW / f"smc_{w}_{part}.npz", ts=ts, m=m, cnt=np.stack([a for a, _ in r]), logp=np.stack([b for _, b in r])); print(w, part, "done", flush=True)

def analyse():
    PN = S.pn4(); pn0 = np.array([PN[g] for g in S.comps(4, tasks())]); res = {"w": {}}; fit1 = lambda W, p: S.beta_fit(W, -p)[0]
    for w in WID:
        z, use = usable(w); c = np.zeros((2, 3, 200, 16)); m = np.full(200, np.nan)
        for q in range(4): s = np.load(RAW / f"smc_{w}_{q}.npz"); c[:, :, s["ts"]] = s["cnt"]; m[s["ts"]] = s["m"]
        ok = (c[:, 2].sum(2) > 0).all(0); p = c[:, :, ok] / c[:, :, ok].sum(3, keepdims=True); tv = float(.5 * np.abs(p[0, 2] - p[1, 2]).sum(1).mean()); p = p.mean(0); pn = pn0[ok]
        W = np.array([np.bincount(a[f], minlength=16) for a, f in zip(z["ix"].reshape(-1, SEEDS)[ok, REF:], z["fit"].reshape(-1, SEEDS)[ok, REF:])], float); N = W.sum(); ll = lambda q: float((W * q).sum() / N); L = S.smooth(p)
        bm, bi = fit1(W, pn), [fit1(p[l], pn) for l in range(3)]; r = np.random.default_rng(0); T = len(pn); B = [(fit1(p[2][i], pn[i]) / fit1(W[i], pn[i])) for i in (r.integers(0, T, T) for _ in range(300))]
        res["w"][w] = dict(usable=len(use), reached=int(ok.sum()), replicate_tv=tv, fit=float(z["fit"].mean()), median_margin=float(np.nanmedian(m)), beta_measured=bm, beta_implied_raw=bi, ratio=bi[2] / bm, ratio_half=bi[1] / bm, ratio_ci=np.percentile(B, [2.5, 97.5]).tolist(),
            beta_implied_smoothed=fit1(np.exp(L[2]), pn), ll=dict(prior=ll(L[0]), half=ll(L[1]), margin=ll(L[2]), path_norm_frozen=ll(S.lsm(-3.2557 * pn))), gain=ll(L[2]) - ll(L[0]), m=m.tolist())
    X = res["w"]; gate = all(x["reached"] >= 180 and x["replicate_tv"] <= .2 for x in X.values()); v = lambda a, b: ("HELD" if a else "BROKEN" if b else "NEITHER") if gate else "NEITHER"
    r = [x["ratio"] for x in X.values()]; h = [x["ratio_half"] for x in X.values()]; g = [x["gain"] for x in X.values()]; a, b = np.array(X[4].pop("m")), np.array(X[32].pop("m")); X[16].pop("m"); k = ~np.isnan(a) & ~np.isnan(b); gr = float(np.median(b[k] / a[k]))
    vm = lambda x, y: "HELD" if x else "BROKEN" if y else "NEITHER"
    res.update(gate=gate, margin_growth_4_to_32=gr, verdicts={"H375.1": v(min(r) >= .9 and max(r) <= 1.1, min(r) < .8 or max(r) > 1.25), "H375.2": v(max(h) <= .85, max(h) >= .95), "H375.3": v(min(g) >= .2, min(g) <= 0), "H375.4": vm(gr >= 1.1, gr <= 1.0)})
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))

if __name__ == "__main__":
    {"nets": lambda: nets(int(sys.argv[2])), "smc": lambda: smc(int(sys.argv[2]), int(sys.argv[3])), "analyse": analyse}[sys.argv[1]]()
