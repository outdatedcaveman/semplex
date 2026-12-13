"""Spike 121303. Commit predictions before run."""
import json
import sys

import numpy as np

from experiments.spike121302 import old, relu, root, write, x

pred = root / "spike121303_predictions.json"
out = root / "spike121303.json"


def predict():
    from scipy.optimize import linprog
    rows = []
    for n in (121301, 121302):
        rows.extend(json.loads((root / f"spike{n}_predictions.json").read_text())["tasks"])
    assert len({r["table"] for r in rows}) == len(rows) == 284
    u = np.random.default_rng(15500).standard_normal((512, 5))
    u /= np.linalg.norm(u, axis=1, keepdims=True)
    phi = np.maximum(np.c_[x, np.ones(16)] @ u.T, 0)
    features = np.c_[phi, -phi, np.ones(16), -np.ones(16)]
    obj = np.r_[np.ones(1024), 0., 0.]
    for row in rows:
        costs = []
        for h in (0, 1):
            y = 2 * (((row["table"] + h) >> np.arange(16)) & 1) - 1
            design = y[:, None] * features
            sol = linprog(obj, A_ub=-design, b_ub=-np.ones(16), method="highs")
            assert sol.success and (design @ sol.x).min() > 1 - 1e-6
            costs.append(float(sol.fun))
        row.update(relu_costs=costs, R=float(1 / (1 + np.exp(costs[1]-costs[0]))))
    write(pred, dict(tasks=rows))


def analyse(rows, filtered):
    pairs = []
    for a, b in zip(rows[::2], rows[1::2]):
        if filtered and min(a["joint"], b["joint"]) < 24:
            continue
        d = {k: b[k]-a[k] for k in "CWIPR"}
        d.update(Z=0., F=float(.5 * np.sign(d["C"])))
        for arm in ("tanh", "relu"):
            def freq(row):
                mask = np.array(row["mask"]) if filtered else np.ones(32, dtype=bool)
                return float((np.array(row[arm]["held"])[mask] > 0).mean())
            d[arm] = freq(b) - freq(a)
        pairs.append(d)
    if not pairs:
        return dict(eligible=0, scores=[None]*4)
    t, r = [{k: float(np.mean([abs(d[k]-d[arm]) for d in pairs]))
             for k in "CWIPRZF"} for arm in ("tanh", "relu")]
    scores = [(t["P"]-t["W"])-(r["P"]-r["W"]), r["P"]-r["R"],
              (t["R"]-t["P"])-(r["R"]-r["P"]),
              (min(t[k]+r[k] for k in t)-t["W"]-r["R"])/2]
    return dict(eligible=len(pairs), tanh=t, relu=r, scores=scores)


def run():
    rows = json.loads(pred.read_text())["tasks"]
    tables = np.array([r["table"] for r in rows])
    y = 2 * ((tables[:, None] >> np.arange(1, 16)) & 1) - 1
    joint = np.ones((len(rows), 32), dtype=bool)
    for name, fn in (("tanh", old.train), ("relu", relu)):
        logits = fn(x, y, 12130317)
        fit = np.all(logits[:, :, 1:] * y[:, None, :] > 0, axis=2)
        print(name, fit.sum(), flush=True)
        joint &= fit
        for row, mask, held in zip(rows, fit, logits[:, :, 0]):
            row[name] = dict(fit=mask.tolist(), held=held.tolist())
    for row, mask in zip(rows, joint):
        row.update(mask=mask.tolist(), joint=int(mask.sum()))
    data = analyse(rows, True)
    data.update(unfiltered=analyse(rows, False), joint=int(joint.sum()))
    data["verdicts"] = ["NO VERDICT" if data["eligible"] < 120 else
                        "HELD" if s >= bar else "BROKEN" if s <= 0 else "NEITHER"
                        for s, bar in zip(data["scores"], [.04, .01, .02, .005])]
    print(data)
    write(out, dict(tasks=rows, **data))


if __name__ == "__main__":
    {"predict": predict, "run": run}[sys.argv[1]]()
