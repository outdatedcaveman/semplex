"""Spike 281: do networks climb the codimension ladder during training? (CF7 ordering consequence)

python -m experiments.spike281 run   -> experiments/results/spike281.json
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from cerp.atlas import transforms

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "experiments" / "results" / "spike281.json"
H, LR, STEPS, SEEDS, INIT, PLATEAU = 8, 0.05, 30000, 3, 0.05, 50


def cost_table():
    table = json.loads((ROOT / "atlas" / "table_n4.json").read_text())
    TR = transforms(4)
    cost = np.full(1 << 16, -1, dtype=np.int64)
    for e in table:
        f = e["class_rep"]
        c = e["neurons_hi"] if e["neurons_lo"] == e["neurons_hi"] else -1
        for (_, _, idx) in TR:
            g = sum(((f >> int(idx[x])) & 1) << x for x in range(16))
            cost[g] = c
            cost[g ^ 0xFFFF] = c
    assert (cost >= 0).all()
    return table, cost


def run():
    table, cost = cost_table()
    targets = [e["class_rep"] for e in table
               if e["neurons_lo"] == e["neurons_hi"] and e["neurons_hi"] in (3, 4, 5)]
    X = np.array([[1.0 if (x >> j) & 1 else -1.0 for j in range(4)] for x in range(16)])
    runs = [(t, s) for t in targets for s in range(SEEDS)]
    R = len(runs)
    T = np.array([[1.0 if (t >> x) & 1 else -1.0 for x in range(16)] for t, _ in runs])
    rng = np.random.default_rng(281)
    W1 = rng.normal(0, INIT, (R, H, 4))
    b1 = np.zeros((R, H))
    W2 = rng.normal(0, INIT, (R, H))
    b2 = np.zeros(R)
    pw = (1 << np.arange(16)).astype(np.int64)
    traj = np.zeros((STEPS, R), dtype=np.int64)
    for step in range(STEPS):
        Z = np.einsum("rhi,ni->rnh", W1, X) + b1[:, None, :]
        Hh = np.tanh(Z)
        out = np.einsum("rnh,rh->rn", Hh, W2) + b2[:, None]
        traj[step] = ((out > 0).astype(np.int64) * pw).sum(axis=1)
        err = (out - T) / 16.0                       # d(MSE/2)/d out
        gW2 = np.einsum("rn,rnh->rh", err, Hh)
        gb2 = err.sum(axis=1)
        dZ = err[:, :, None] * W2[:, None, :] * (1 - Hh ** 2)
        gW1 = np.einsum("rnh,ni->rhi", dZ, X)
        gb1 = dZ.sum(axis=1)
        W1 -= LR * gW1
        b1 -= LR * gb1
        W2 -= LR * gW2
        b2 -= LR * gb2
    rows = []
    for r, (t, s) in enumerate(runs):
        seq = traj[:, r]
        plats = []
        start = 0
        for i in range(1, STEPS + 1):
            if i == STEPS or seq[i] != seq[start]:
                if i - start >= PLATEAU:
                    plats.append((int(seq[start]), start, i - start))
                start = i
        converged = bool(plats) and plats[-1][0] == t and int(seq[-1]) == t
        costs = [int(cost[p[0]]) for p in plats]
        nondec = all(costs[i] <= costs[i + 1] for i in range(len(costs) - 1))
        inter = [p for p in plats[1:-1] if p[0] != plats[0][0] and p[0] != t] if len(plats) >= 3 else []
        rows.append({"target": int(t), "seed": s, "target_cost": int(cost[t]), "converged": converged,
                     "plateau_costs": costs, "plateau_funcs": [p[0] for p in plats],
                     "plateau_lengths": [p[2] for p in plats], "nondecreasing": nondec,
                     "has_intermediate": bool(inter),
                     "intermediate_below_target": sum(1 for p in inter if cost[p[0]] < cost[t]),
                     "n_intermediate": len(inter)})
    conv = [x for x in rows if x["converged"]]
    f1 = float(np.mean([x["nondecreasing"] for x in conv])) if conv else None
    f2 = float(np.mean([x["has_intermediate"] for x in conv])) if conv else None
    v1 = "NO VERDICT" if f1 is None else "HELD" if f1 >= 0.9 else "BROKEN" if f1 < 0.6 else "NEITHER"
    v2 = "NO VERDICT" if f2 is None else "HELD" if f2 >= 0.5 else "BROKEN" if f2 < 0.2 else "NEITHER"
    ninter = sum(x["n_intermediate"] for x in conv)
    below = sum(x["intermediate_below_target"] for x in conv)
    npl = {}
    for x in conv:
        npl[len(x["plateau_costs"])] = npl.get(len(x["plateau_costs"]), 0) + 1
    out = {"config": {"H": H, "lr": LR, "steps": STEPS, "seeds": SEEDS, "init": INIT, "plateau": PLATEAU},
           "n_runs": R, "n_converged": len(conv), "frac_nondecreasing": f1, "frac_intermediate": f2,
           "intermediate_plateaus": ninter, "intermediate_below_target": below,
           "plateau_count_hist": npl, "runs": rows,
           "verdicts": {"H281.1": v1, "H281.2": v2}}
    OUT.write_text(json.dumps(out, indent=1))
    print(json.dumps({k: out[k] for k in ("n_runs", "n_converged", "frac_nondecreasing", "frac_intermediate",
                                          "intermediate_plateaus", "intermediate_below_target",
                                          "plateau_count_hist", "verdicts")}, indent=1))


if __name__ == "__main__":
    {"run": run}[sys.argv[1]]()
