"""Spike 374 (pre-registered).  python -m experiments.spike374 nets | smc PART (0..3) | analyse"""
import json, sys
import numpy as np
from experiments import msmc as S
from experiments.spike218 import tasks, RAW as R218
RAW = S.RES / "spike374_raw"; OUT = S.RES / "spike374.json"; SEEDS, REF, BETA = 20, 10, 3.2557

def nets():
    RAW.mkdir(exist_ok=True); ix, fit, mu = S.train_w(6, tasks(), SEEDS, 37_400); np.savez(RAW / "nets.npz", ix=ix, fit=fit, mu=mu); print("fit", fit.mean())

def smc(part):
    z = np.load(RAW / "nets.npz"); ts = np.arange(100)[part::4]; m = S.task_median(z["mu"], z["fit"], SEEDS, REF)[ts]; TK = [tasks()[t] for t in ts]
    r = [S.smc(6, TK, np.outer(m, [0, .5, 1.]), 37_450 + 10 * j + part, maxlev=400) for j in (0, 1)]; np.savez(RAW / f"smc_{part}.npz", ts=ts, cnt=np.stack([a for a, _ in r]), logp=np.stack([b for _, b in r])); print(part, "done", flush=True)

def analyse():
    c = np.zeros((2, 3, 100, 64)); lp = np.zeros((2, 3, 100))
    for q in range(4): z = np.load(RAW / f"smc_{q}.npz"); c[:, :, z["ts"]] = z["cnt"]; lp[:, :, z["ts"]] = z["logp"]
    P = {}
    for f in R218.glob("pn_*.json"): P.update({int(k): v for k, v in json.loads(f.read_text()).items()})
    raw = np.array([[np.nan if P.get(g) is None else P[g] for g in r] for r in S.comps(6, tasks())]); pn = np.where(np.isnan(raw), np.nanmax(raw, 1, keepdims=True) + 1, raw)
    z = np.load(RAW / "nets.npz"); ok = (c[:, 2].sum(2) > 0).all(0); p = c / np.maximum(c.sum(3, keepdims=True), 1); tv = .5 * np.abs(p[0] - p[1]).sum(2)[:, ok].mean(1); L = S.smooth(p.mean(0))[:, ok]; pn = pn[ok]
    W = S.counts(z["ix"], z["fit"], SEEDS, slice(REF, SEEDS), 64)[ok]; ref = S.counts(z["ix"], z["fit"], SEEDS, slice(0, REF), 64)[ok]; N = W.sum(); ll = lambda q: float((W * q).sum() / N); q = S.lsm(-BETA * pn)
    seed = np.log((ref + .125) / (ref + .125).sum(1, keepdims=True)); bits = ((np.arange(64)[:, None] >> np.arange(6)) & 1).astype(bool); bm, bi = S.beta_fit(W, -pn)[0], S.beta_fit(np.exp(L[2]), -pn)[0]
    g, d = ll(L[2]) - ll(L[0]), ll(L[2]) - ll(q); r = bi / bm; gate = bool(ok.sum() >= 90 and tv[2] <= .25); v = lambda a, b: ("HELD" if a else "BROKEN" if b else "NEITHER") if gate else "NEITHER"
    res = dict(gate=dict(reached=int(ok.sum()), replicate_tv=tv.tolist(), ok=gate), median_log_prob=np.nanmedian(lp, (0, 2)).tolist(), fit=float(z["fit"].mean()), ll=dict(uniform=float(-np.log(64)), prior=ll(L[0]), half=ll(L[1]), margin=ll(L[2]), path_norm=ll(q), seeds=ll(seed)),
        gain=g, gain_ci=S.boot((W * (L[2] - L[0])).sum(1), W.sum(1)), vs_pn=d, vs_pn_ci=S.boot((W * (L[2] - q)).sum(1), W.sum(1)), beta_measured=bm, beta_implied=bi, ratio=r,
        agree=dict(margin=S.agree(W, L[2], bits), path_norm=S.agree(W, q, bits), prior=S.agree(W, L[0], bits), seeds=S.agree(W, seed, bits)),
        verdicts={"H374.1": v(g >= .3, g <= 0), "H374.2": v(d >= -.15, d < -.5), "H374.3": v(.85 <= r <= 1.15, r < .7 or r > 1.3)}); OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))

if __name__ == "__main__":
    {"nets": nets, "smc": lambda: smc(int(sys.argv[2])), "analyse": analyse}[sys.argv[1]]()
