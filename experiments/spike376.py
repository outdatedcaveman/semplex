"""Spike 376 (pre-registered).  python -m experiments.spike376 nets ARM WIDTH | analyse      ARM: fixed matched gd adam"""
import json, sys
import numpy as np
from experiments import msmc as S, spike36 as S36, spike139 as S139, spike375 as S375
from experiments.spike369 import tasks as T369
RAW = S.RES / "spike376_raw"; OUT = S.RES / "spike376.json"; SEEDS, n, K = 20, 4, 16; B0, B1, CONST = 1.198, 0.988, 3.2557
WID = (4, 8, 16, 32, 64); CK = {"fixed": (400, 3000), "matched": (400, 3000), "gd": (400, 1600, 6400, 25600), "adam": (400, 1600, 6400, 25600)}

def tasks():
    hi = S139.table(); old = {t[0] for t in json.loads((S139.RAW / "runs.json").read_text())["tasks"]} | {t[2] for t in T369()[0]} | {t[0] for t in S375.tasks()}; rng = np.random.default_rng(37_600); out = []
    for cost in (3, 4):
        for f in rng.choice(np.array([f for f in np.flatnonzero(hi == cost) if int(f) not in old]), 100, replace=False): out.append((int(f), int(sum(1 << int(x) for x in rng.permutation(16)[:12]))))
    return out

def nets(arm, w):
    RAW.mkdir(exist_ok=True); TK = tasks(); XS = (2 * S36.pts(n) - 1).astype(np.float32); sc = np.sqrt(8 / w) if arm == "matched" else 1.0; lr = np.float32(1.0 if arm == "gd" else .03 * sc); wd = .03 if arm in ("fixed", "matched") else 0.
    Y = np.array([[(f >> x) & 1 for x in range(K)] for f, _ in TK for _ in range(SEEDS)], np.float32); C = np.array([[(c >> x) & 1 for x in range(K)] for _, c in TK for _ in range(SEEDS)], np.float32); Cn = C / C.sum(1, keepdims=True)
    B = len(Y); rng = np.random.default_rng(37_610 + w); nr = lambda s, *z: rng.normal(0, s, z).astype(np.float32); p = {"W1": nr(.5, B, w, n), "b1": nr(.5, B, w), "W2": nr(.5 * sc, B, w), "b2": np.zeros(B, np.float32)}
    mo = {k: np.zeros_like(v) for k, v in p.items()}; ve = {k: np.zeros_like(v) for k, v in p.items()}; R = {k: [] for k in ("ix", "fit", "norm", "mean", "min", "loss")}
    def fwd(): h = np.tanh(np.matmul(p["W1"], XS.T) + p["b1"][:, :, None]); return h, np.matmul(p["W2"][:, None], h)[:, 0] + p["b2"][:, None]
    for t in range(1, CK[arm][-1] + 1):
        h, z = fwd(); dz = (1 / (1 + np.exp(-np.clip(z, -60, 60))) - Y) * Cn; dh = p["W2"][:, :, None] * (1 - h * h) * dz[:, None]
        g = {"W2": np.matmul(h, dz[:, :, None])[:, :, 0], "b2": dz.sum(1), "W1": np.matmul(dh, XS), "b1": dh.sum(2)}
        for k in p:
            if arm == "gd": p[k] = p[k] - lr * g[k]; continue
            mo[k] = .9 * mo[k] + .1 * g[k]; ve[k] = .999 * ve[k] + .001 * g[k] ** 2; p[k] = (p[k] - lr * (mo[k] / (1 - .9 ** t)) / (np.sqrt(ve[k] / (1 - .999 ** t)) + 1e-8) - lr * wd * p[k]).astype(np.float32)
        if t in CK[arm]:
            _, z = fwd(); o = z >= 0; a = (2 * Y - 1) * z; fit = ((o == Y.astype(bool)) | (C == 0)).all(1)
            for k, v in dict(ix=S.comp_index(n, TK, SEEDS, o), fit=fit, norm=S.net_margin(n, TK, SEEDS, p), mean=(a * Cn).sum(1), min=np.where(C > 0, a, np.inf).min(1), loss=(np.logaddexp(0, -a) * Cn).sum(1)).items(): R[k].append(v)
            print(arm, w, t, round(float(fit.mean()), 4), flush=True)
    np.savez_compressed(RAW / f"{arm}_{w}.npz", **{k: np.stack(v) for k, v in R.items()})

def analyse():
    PN = S.pn4(); pn = np.array([PN[g] for g in S.comps(4, tasks())]); X = {}; r = np.random.default_rng(0); I = [r.integers(0, 200, 200) for _ in range(300)]
    for arm, w in [("fixed", w) for w in WID] + [("matched", w) for w in WID] + [("gd", 8), ("adam", 8)]:
        z = np.load(RAW / f"{arm}_{w}.npz")
        for i, t in enumerate(CK[arm]):
            f = z["fit"][i]; W = S.counts(z["ix"][i], f, SEEDS, slice(None), 16); b = S.beta_fit(W, -pn)[0]; m = float(np.median(z["mean"][i][f])); pr = float(B0 + B1 * np.log(m)); ll = lambda b: float((W * S.lsm(-b * pn)).sum() / W.sum())
            X[f"{arm}_{w}_{t}"] = dict(arm=arm, w=w, t=t, fit=float(f.mean()), beta=b, ci=np.percentile([S.beta_fit(W[j], -pn[j])[0] for j in I], [2.5, 97.5]).tolist(), m_mean=m, m_min=float(np.median(z["min"][i][f])), m_norm=float(np.median(z["norm"][i][f])), loss=float(np.median(z["loss"][i][f])), pred=pr, err=abs(pr - b) / b, err_const=abs(CONST - b) / b, ll_refit=ll(b), ll_pred=ll(pr), ll_const=ll(CONST))
    U = {k: x for k, x in X.items() if x["fit"] >= .5}; V = lambda a, b: "HELD" if a else "BROKEN" if b else "NEITHER"; E = lambda s: [x["err"] for x in s]
    a = [x for x in U.values() if x["arm"] == "fixed" and x["t"] == 3000]; ab = [x for x in U.values() if x["arm"] in ("fixed", "matched")]; c = [x for x in U.values() if x["arm"] in ("gd", "adam")]; q = float(np.mean(E(ab)) / np.mean([x["err_const"] for x in ab])); rt = {s: X[f"{s}_64_3000"]["beta"] / X[f"{s}_4_3000"]["beta"] for s in ("fixed", "matched")}; rm = rt["matched"]
    res = dict(cells=X, excluded=sorted(set(X) - set(U)), max_err_width=max(E(a)), mae_ratio_to_constant=q, max_err_optimizers=max(E(c)), width_ratio_64_4=rt,
        verdicts={"H376.1": V(max(E(a)) <= .10, max(E(a)) > .20), "H376.2": V(q <= .5, q >= 1), "H376.3": V(max(E(c)) <= .10, max(E(c)) > .25), "H376.4": V(1 / 1.07 <= rm <= 1.07, rm >= 1.2 or rm <= 1 / 1.2)})
    OUT.write_text(json.dumps(res, indent=1)); print(*(f"{k:18s} fit {x['fit']:.2f} beta {x['beta']:.2f} ({x['ci'][0]:.2f}-{x['ci'][1]:.2f}) pred {x['pred']:.2f} m {x['m_mean']:.2f} min {x['m_min']:.2f} norm {x['m_norm']:.4f} loss {x['loss']:.1e} ll {x['ll_refit']:.3f} {x['ll_pred']:.3f} {x['ll_const']:.3f}" for k, x in X.items()), sep="\n"); print(json.dumps({k: v for k, v in res.items() if k != "cells"}, indent=1))

if __name__ == "__main__":
    nets(sys.argv[2], int(sys.argv[3])) if sys.argv[1] == "nets" else analyse()
