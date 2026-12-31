"""Spike 373 (pre-registered).  python -m experiments.spike373 nets OPT | smc PART | analyse"""
import json, sys
import numpy as np
from experiments import msmc as S, spike36 as S36, spike139 as S139
from experiments.spike348 import anf_stats
from experiments.spike370 import tasks
RAW = S.RES / "spike373_raw"; OUT = S.RES / "spike373.json"; SEEDS, REF, M, n, K = 20, 10, 8, 4, 16
OPTS, CK = ("gd", "adam", "adamw"), (400, 1600, 6400, 25600); FR = np.linspace(0, 1, 11)

def nets(opt):
    RAW.mkdir(exist_ok=True); TK = tasks(); XS = (2 * S36.pts(n) - 1).astype(np.float32)
    Y = np.array([[(f >> x) & 1 for x in range(K)] for f, _ in TK for _ in range(SEEDS)], dtype=np.float32); C = np.array([[(c >> x) & 1 for x in range(K)] for _, c in TK for _ in range(SEEDS)], dtype=np.float32)
    B = len(Y); rng = np.random.default_rng(37_300)
    p = {"W1": rng.normal(0, .5, (B, M, n)).astype(np.float32), "b1": rng.normal(0, .5, (B, M)).astype(np.float32), "W2": rng.normal(0, .5, (B, M)).astype(np.float32), "b2": np.zeros(B, np.float32)}
    mo = {k: np.zeros_like(v) for k, v in p.items()}; ve = {k: np.zeros_like(v) for k, v in p.items()}; R = {"ix": [], "fit": [], "mu": []}; Cn = C / C.sum(1, keepdims=True)
    for t in range(1, CK[-1] + 1):
        h = np.tanh(np.matmul(p["W1"], XS.T) + p["b1"][:, :, None]); z = np.matmul(p["W2"][:, None], h)[:, 0] + p["b2"][:, None]
        dz = (1 / (1 + np.exp(-np.clip(z, -60, 60))) - Y) * Cn; dh = p["W2"][:, :, None] * (1 - h * h) * dz[:, None]
        g = {"W2": np.matmul(h, dz[:, :, None])[:, :, 0], "b2": dz.sum(1), "W1": np.matmul(dh, XS), "b1": dh.sum(2)}
        for k in p:
            if opt == "gd": p[k] = p[k] - g[k]
            else:
                mo[k] = .9 * mo[k] + .1 * g[k]; ve[k] = .999 * ve[k] + .001 * g[k] ** 2
                p[k] = p[k] - .03 * (mo[k] / (1 - .9 ** t)) / (np.sqrt(ve[k] / (1 - .999 ** t)) + 1e-8) - (.03 * .003 * p[k] if opt == "adamw" else 0)
        if t in CK:
            z = np.matmul(p["W2"][:, None], np.tanh(np.matmul(p["W1"], XS.T) + p["b1"][:, :, None]))[:, 0] + p["b2"][:, None]; o = z >= 0
            R["ix"].append(S.comp_index(n, TK, SEEDS, o)); R["fit"].append(((o == Y.astype(bool)) | (C == 0)).all(1)); R["mu"].append(S.net_margin(n, TK, SEEDS, p)); print(opt, t, R["fit"][-1].mean(), flush=True)
    np.savez_compressed(RAW / f"nets_{opt}.npz", **{k: np.stack(v) for k, v in R.items()})

def med():
    out = np.full((3, 4, 200), np.nan)
    for a, o in enumerate(OPTS):
        z = np.load(RAW / f"nets_{o}.npz")
        for b in range(4): out[a, b] = S.task_median(z["mu"][b], z["fit"][b], SEEDS, REF)
    return out

def smc(part):
    ts = np.arange(200)[part::4]; tg = np.outer(np.nanmax(med(), (0, 1)), FR)[ts]; TK = [tasks()[t] for t in ts]; r = [S.smc(n, TK, tg, 37_350 + 10 * j + part, NP=3000) for j in (0, 1)]
    np.savez(RAW / f"smc_{part}.npz", ts=ts, cnt=np.stack([a for a, _ in r]), logp=np.stack([b for _, b in r])); print(part, "done", flush=True)

def analyse():
    m = med(); c = np.zeros((2, 11, 200, 16))
    for q in range(4): z = np.load(RAW / f"smc_{q}.npz"); c[:, :, z["ts"]] = z["cnt"]
    p = c / np.maximum(c.sum(3, keepdims=True), 1); ok = (c[:, -1].sum(2) > 0).all(0) & ~np.isnan(m).any((0, 1)); tv = float(.5 * np.abs(p[0, -1] - p[1, -1]).sum(1)[ok].mean())
    G = S.smooth(p.mean(0)); PN = S.pn4(); TK = tasks(); CP = S.comps(4, TK); pn = np.array([PN[g] for g in CP]); nv = np.array([[anf_stats(g)[2] for g in r] for r in CP], float); mx = np.nanmax(m, (0, 1)); res = {"cells": {}}
    for a, o in enumerate(OPTS):
        z = np.load(RAW / f"nets_{o}.npz")
        for b, t in enumerate(CK):
            W = S.counts(z["ix"][b], z["fit"][b], SEEDS, slice(REF, SEEDS), 16)[ok]; ref = S.counts(z["ix"][b], z["fit"][b], SEEDS, slice(0, REF), 16)[ok]
            u = np.clip(m[a, b] / mx, 0, 1) * 10; i = np.minimum(u.astype(int), 9); f = (u - i)[:, None]; ar = np.arange(200); L = S.lsm((1 - f) * G[i, ar] + f * G[i + 1, ar])[ok]; N = W.sum(); ll = lambda q: float((W * q).sum() / N)
            bm = S.beta_fit(W, -pn[ok])[0]; res["cells"][f"{o}_{t}"] = dict(margin=float(np.median(m[a, b][ok])), prior=ll(G[0][ok]), margin_prior=ll(L), path_norm_fitted=ll(S.lsm(-bm * pn[ok])), seeds=ll(np.log((ref + .5) / (ref + .5).sum(1, keepdims=True))),
                gain=ll(L) - ll(G[0][ok]), beta_measured=bm, beta_implied=S.beta_fit(np.exp(L), -pn[ok])[0])
    X = res["cells"]; bm = [x["beta_measured"] for x in X.values()]; bi = [x["beta_implied"] for x in X.values()]; r = float(np.corrcoef(bm, bi)[0, 1]); nvc = {}
    for o in OPTS:
        D = np.load(S.RES / "spike365_raw" / f"{o}.npz"); F, fit = D["F"][-1].reshape(200, 40), D["FIT"][-1].reshape(200, 40); W = np.array([[((F[t] == g) & fit[t]).sum() for g in CP[t]] for t in range(200)], float)
        nvc[o] = dict(nv_alone=S.beta_fit(W, -nv)[0], pn_and_nv=S.beta_fit(W, np.stack([-pn, -nv], 2)))
    gate = ok.sum() >= 180 and tv <= .2; v = lambda g, b, need=True: ("HELD" if g else "BROKEN" if b else "NEITHER") if gate or not need else "NEITHER"
    dm = X["gd_25600"]["beta_measured"] - X["adam_25600"]["beta_measured"]; di = X["gd_25600"]["beta_implied"] - X["adam_25600"]["beta_implied"]; g = [x["gain"] for x in X.values()]; q = [x["pn_and_nv"][1] for x in nvc.values()]
    res.update(gate=dict(reached=int(ok.sum()), replicate_tv=tv, ok=bool(gate)), pearson=r, beta_gap=dict(measured=dm, implied=di), reanalysis=nvc, verdicts={"H373.1": v(min(g) >= .2, min(g) <= 0), "H373.2": v(r >= .8, r <= .3),
        "H373.3": v(abs(dm) >= .15 and dm * di > 0, dm * di < 0 and min(abs(dm), abs(di)) >= .15), "H373.4": v(max(q) <= .5, max(q) >= 1.5, False)}); OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))

if __name__ == "__main__":
    {"nets": lambda: nets(sys.argv[2]), "smc": lambda: smc(int(sys.argv[2])), "analyse": analyse}[sys.argv[1]]()
