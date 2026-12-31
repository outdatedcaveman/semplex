"""Spike 372 (pre-registered).  python -m experiments.spike372 run K | analyse"""
import json, sys
import numpy as np
from experiments import msmc as S
from experiments.spike369 import RAW as R369, KS
RAW = S.RES / "spike372_raw"; OUT = S.RES / "spike372.json"; SEEDS, REF, BETA = 40, 20, 3.2557

def load(k):
    A = json.loads((R369 / f"k{k}.json").read_text()); return A, [(f, m) for f, m, _ in A["tasks"]]

def run(k):
    RAW.mkdir(exist_ok=True); A, TK = load(k); ix, fit, mu = S.train_w(4, TK, SEEDS, 36_910 + k)
    old = np.array(A["nets"]); C = S.comps(4, TK); of = np.array(A["fit"]); same = np.mean([C[i // SEEDS][ix[i]] == old[i] for i in np.flatnonzero(fit & of)])
    m = S.task_median(mu, fit, SEEDS, REF); tg = np.outer(m, [0.0, 0.5, 1.0]); print(k, "same", same, flush=True)
    r = [S.smc(4, TK, tg, 37_200 + 10 * k + j, NP=2000) for j in (0, 1)]
    np.savez(RAW / f"k{k}.npz", ix=ix, fit=fit, mu=mu, m=m, same=same, cnt=np.stack([a for a, _ in r]), logp=np.stack([b for _, b in r])); print(k, "done", flush=True)

def analyse():
    PN = S.pn4(); bits = ((np.arange(16)[:, None] >> np.arange(4)) & 1).astype(bool); res = {"k": {}}
    for k in KS:
        z = np.load(RAW / f"k{k}.npz"); _, TK = load(k); c = z["cnt"]; ok = (c[:, 2].sum(2) > 0).all(0); p = c / np.maximum(c.sum(3, keepdims=True), 1)
        tv = float(0.5 * np.abs(p[0, 2] - p[1, 2]).sum(1)[ok].mean()); L = S.smooth(p.mean(0))[:, ok]; pn = np.array([PN[g] for g in S.comps(4, TK)])[ok]
        W = S.counts(z["ix"], z["fit"], SEEDS, slice(REF, SEEDS), 16)[ok]; ref = S.counts(z["ix"], z["fit"], SEEDS, slice(0, REF), 16)[ok]; N = W.sum(); ll = lambda q: float((W * q).sum() / N)
        q = S.lsm(-BETA * pn); seed = np.log((ref + .5) / (ref + .5).sum(1, keepdims=True)); bm, bi = S.beta_fit(W, -pn)[0], S.beta_fit(np.exp(L[2]), -pn)[0]
        res["k"][k] = dict(reached=int(ok.sum()), replicate_tv=tv, same=float(z["same"]), ll=dict(prior=ll(L[0]), half=ll(L[1]), margin=ll(L[2]), path_norm=ll(q), seeds=ll(seed)),
            gain=ll(L[2]) - ll(L[0]), vs_pn=ll(L[2]) - ll(q), vs_pn_ci=S.boot((W * (L[2] - q)).sum(1), W.sum(1)), beta_measured=bm, beta_implied=bi, ratio=bi / bm,
            agree=dict(margin=S.agree(W, L[2], bits), path_norm=S.agree(W, q, bits), prior=S.agree(W, L[0], bits), seeds=S.agree(W, seed, bits)))
    X = res["k"]; gate = all(x["reached"] >= 180 and x["replicate_tv"] <= .2 and x["same"] >= .999 for x in X.values()); Y = [X[k] for k in KS if k]
    v = lambda g, b, need=True: ("HELD" if g else "BROKEN" if b else "NEITHER") if gate or not need else "NEITHER"
    g = min(x["gain"] for x in X.values()); d = min(x["vs_pn"] for x in X.values()); am = min(x["agree"]["margin"] for x in Y); ap = min(x["agree"]["path_norm"] for x in Y); r = [x["ratio"] for x in X.values()]
    res.update(gate=gate, verdicts={"H372.1": v(g >= .3, g <= .1), "H372.2": v(d >= -.05, d < -.15), "H372.3": v(am >= .85, am < .8), "H372.4": v(ap >= .85, ap < .8, False),
        "H372.5": v(min(r) >= .9 and max(r) <= 1.1, min(r) < .8 or max(r) > 1.2)}); OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))

if __name__ == "__main__":
    run(int(sys.argv[2])) if sys.argv[1] == "run" else analyse()
