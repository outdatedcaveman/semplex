"""Spike 347: gated MLPs at scale against feature-selection baselines (razor law, practical).

Datasets (sklearn, bundled or generated): breast cancer (n_train 100), digits 3 vs 8 (100), wine class 0 vs rest (60),
synthetic make_classification (20 base features: 6 informative, 4 redundant; n = 1000, n_train 150).
u in {0, 1000} added N(0,1) noise features; 4 splits; neural models 1 init each.
Models: dense, dense2, gate1, gate2 (Spike 345's definitions and training: ReLU width 32, GD + momentum, lr 0.05,
3000 steps, weight decay 1e-3); grouplasso = dense MLP with a proximal group soft-threshold on the first-layer input
columns, strength 2e-3 (the convex equivalent of gate1 at its optimum); L1-logistic (LogisticRegressionCV with l1_ratios=(1,),
saga, 6 strengths, 3-fold; the API of scikit-learn 1.10); random forest (300 trees).
usage: python -m experiments.spike347 run | analyse
"""
import json, sys
from pathlib import Path
import numpy as np
from experiments import spike345 as s5

RES = Path(__file__).resolve().parent / "results" / "spike347.json"
DATA = ["cancer", "digits", "wine", "synth"]; US = [0, 1000]; SPLITS = 4; INITS = 1
NN = ["dense", "dense2", "gate1", "gate2"]; ALL = NN + ["grouplasso", "l1logit", "forest"]


def dataset(name):
    from sklearn.datasets import load_wine, make_classification
    if name in ("cancer", "digits"):
        X, y, _ = s5.dataset(name); ntr = 100
        return X, y, ntr
    if name == "wine":
        X, y = load_wine(return_X_y=True); y = (y == 0).astype(float); ntr = 60
    else:
        X, y = make_classification(n_samples=1000, n_features=20, n_informative=6, n_redundant=4, n_clusters_per_class=2,
                                   class_sep=1.0, random_state=347); y = y.astype(float); ntr = 150
    sd = X.std(0); sd[sd == 0] = 1
    return (X - X.mean(0)) / sd, y, ntr


def train_grouplasso(X, y, rng, lam_g=2e-3):
    P = s5.init("dense", X.shape[1], rng); Vel = {k: np.zeros_like(v) for k, v in P.items()}
    for _ in range(s5.STEPS):
        G = s5.forward_backward("dense", P, X, y)
        for k in P:
            reg = s5.LAM * P[k] if k in ("w",) else 0.0          # weight decay on the readout only
            Vel[k] = s5.MOM * Vel[k] + G[k] + reg
            P[k] = P[k] - s5.LR * Vel[k]
        nrm = np.sqrt((P["W1"] ** 2).sum(0)) + 1e-12
        P["W1"] = P["W1"] * np.maximum(0.0, 1 - s5.LR * lam_g / nrm)[None, :]
    return P


def run():
    from sklearn.linear_model import LogisticRegressionCV
    from sklearn.ensemble import RandomForestClassifier
    res = {"cells": {}}
    for dname in DATA:
        X0, y, ntr = dataset(dname)
        for u in US:
            accs = {m: [] for m in ALL}
            for s in range(SPLITS):
                rng = np.random.default_rng(347_000 + s)
                X = np.hstack([X0, rng.standard_normal((X0.shape[0], u))])
                idx = rng.permutation(len(y)); tr, te = idx[:ntr], idx[ntr:]
                for i in range(INITS):
                    for m in NN:
                        P = s5.train(m, X[tr], y[tr], np.random.default_rng(347_100 + 10 * s + i))
                        accs[m].append(float(np.mean(s5.predict(m, P, X[te]) == (y[te] > 0.5))))
                    P = train_grouplasso(X[tr], y[tr], np.random.default_rng(347_100 + 10 * s + i))
                    accs["grouplasso"].append(float(np.mean(s5.predict("dense", P, X[te]) == (y[te] > 0.5))))
                lr = LogisticRegressionCV(alphas=6, l1_ratios=(1.0,), cv=3, solver="saga", max_iter=3000, scoring="accuracy").fit(X[tr], y[tr])
                accs["l1logit"].append(float(lr.score(X[te], y[te])))
                rf = RandomForestClassifier(n_estimators=300, random_state=s, n_jobs=1).fit(X[tr], y[tr])
                accs["forest"].append(float(rf.score(X[te], y[te])))
            res["cells"][f"{dname}_{u}"] = accs
            print(dname, u, {m: round(float(np.mean(a)), 4) for m, a in accs.items()}, flush=True)
    RES.write_text(json.dumps(res, indent=1))


def analyse():
    res = json.loads(RES.read_text()); c = res["cells"]
    m = lambda d, u, k: float(np.mean(c[f"{d}_{u}"][k]))
    avg = lambda u, k: float(np.mean([m(d, u, k) for d in DATA]))
    v = {"H347.1": all(m(d, 1000, "gate2") > m(d, 1000, "dense") for d in DATA),
         "H347.2": avg(1000, "gate2") >= avg(1000, "l1logit") and avg(1000, "gate2") >= avg(1000, "forest"),
         "H347.3": abs(avg(1000, "dense2") - avg(1000, "dense")) <= 0.02,
         "H347.4": avg(1000, "gate2") > avg(1000, "grouplasso"),
         "H347.5": abs(avg(1000, "gate1") - avg(1000, "grouplasso")) <= 0.02}
    v = {k: ("HELD" if x else "BROKEN") for k, x in v.items()}
    table = {f"{d}_{u}": {k: m(d, u, k) for k in ALL} for d in DATA for u in US}
    res.update(verdicts=v, table=table, avg={u: {k: avg(u, k) for k in ALL} for u in US})
    RES.write_text(json.dumps(res, indent=1))
    print(json.dumps({"verdicts": v, "avg": res["avg"]}, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
