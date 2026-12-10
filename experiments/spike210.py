"""Spike 210 (pre-registered in SPIKE_210_REPORT.md): do nets sample a Gibbs law over their own description cost?

No training: reuses Spike 139's runs at n = 4 (exact atlas costs).

  python -m experiments.spike210 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from cerp import loglin
from experiments import spike139 as S139

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "experiments" / "results" / "spike210.json"
RAW = ROOT / "experiments" / "results" / "spike210_raw"
N, K, SEEDS, MSEEDS = 4, 16, S139.SEEDS, S139.MSEEDS


def kernel_matrix():
    X = S139.XT  # [x; 1] with x in {-1, 1}^4
    S = X @ X.T / (N + 1); d = np.diag(S)
    nngp = (2 / np.pi) * np.arcsin(2 * S / np.sqrt(np.outer(1 + 2 * d, 1 + 2 * d)))
    return nngp + X @ X.T


def kernel_completion(Kxx, f, seen):
    s = np.array(seen); y = np.array([2 * ((f >> x) & 1) - 1 for x in s], float)
    a = np.linalg.solve(Kxx[np.ix_(s, s)] + 1e-6 * np.eye(len(s)), y)
    return {x: int(Kxx[x, s] @ a > 0) for x in range(K) if x not in seen}


def run():
    RAW.mkdir(parents=True, exist_ok=True)
    hi = S139.table(); D = json.loads((S139.RAW / "runs.json").read_text()); Kxx = kernel_matrix(); rows = []
    for i, (f, mask, cost) in enumerate(D["tasks"]):
        seen = [x for x in range(K) if (mask >> x) & 1]; held = [x for x in range(K) if not (mask >> x) & 1]
        base = f & ~sum(1 << x for x in held); kc = kernel_completion(Kxx, f, seen); comps = []
        for b in range(1 << len(held)):
            g = base | sum(1 << x for t, x in enumerate(held) if (b >> t) & 1)
            comps.append({"g": g, "C": int(hi[g]), "K": int(sum(((g >> x) & 1) != kc[x] for x in held))})
        idx = {c["g"]: t for t, c in enumerate(comps)}
        nets = [D["nets"][i * SEEDS + j] for j in range(SEEDS) if D["nets_fit"][i * SEEDS + j]]
        flow = [D["flow300"][i * MSEEDS + j] for j in range(MSEEDS) if D["fit300"][i * MSEEDS + j]]

        def counts(L):
            c = np.zeros(len(comps))
            for g in L:
                if g in idx:
                    c[idx[g]] += 1
            return c.tolist()
        rows.append({"task": i, "cost": cost, "comps": comps, "nets": counts(nets), "flow": counts(flow)})
    (RAW / "rows.json").write_text(json.dumps(rows))
    print("tasks", len(rows), "net runs", sum(sum(r["nets"]) for r in rows), "flow runs", sum(sum(r["flow"]) for r in rows))


FEATS = {
    "M0": lambda c, m: [0.0],
    "M1": lambda c, m: [float(c["C"] == m)],
    "M2": lambda c, m: [-float(c["C"])],
    "M4": lambda c, m: [-float(c["C"]), -float(c["K"])],
}


def groups(rows, model, who):
    out = []
    for r in rows:
        m = min(c["C"] for c in r["comps"])
        out.append((np.array(r[who]), np.array([FEATS[model](c, m) for c in r["comps"]])))
    return out


def nll_per_run(theta, G):
    n = sum(C.sum() for C, _ in G)
    return loglin._terms(np.asarray(theta, float), G)[0] / n


def heldout(rows, model, who_fit="nets", who_eval="nets"):
    k = len(FEATS[model]({"C": 0, "K": 0}, 0)); A = [r for r in rows if r["task"] % 2 == 0]; B = [r for r in rows if r["task"] % 2 == 1]; ll = []; th = []
    for fit_rows, ev_rows in ((A, B), (B, A)):
        t = np.zeros(k) if model == "M0" else loglin.fit(groups(fit_rows, model, who_fit), k)[0]
        th.append(t.tolist()); ll.append(-nll_per_run(t, groups(ev_rows, model, who_eval)))
    return float(np.mean(ll)), th


def analyse():
    rows = json.loads((RAW / "rows.json").read_text()); res = {"ll": {}, "theta": {}}
    for mdl in FEATS:
        res["ll"][mdl], res["theta"][mdl] = heldout(rows, mdl)
    b3 = loglin.fit(groups([r for r in rows if r["cost"] == 3], "M2", "nets"), 1)[0][0]
    b4 = loglin.fit(groups([r for r in rows if r["cost"] == 4], "M2", "nets"), 1)[0][0]
    res["beta_cost3"], res["beta_cost4"] = float(b3), float(b4); rel = abs(b3 - b4) / (abs(b3 + b4) / 2)
    res["beta_rel_diff"] = float(rel)
    th_n = loglin.fit(groups(rows, "M4", "nets"), 2)[0]; th_f = loglin.fit(groups(rows, "M4", "flow"), 2)[0]
    Gf = groups(rows, "M4", "flow"); gap = nll_per_run(th_n, Gf) - nll_per_run(th_f, Gf)
    res["theta_M4_nets"], res["theta_M4_flow"], res["flow_transfer_gap"] = th_n.tolist(), th_f.tolist(), float(gap)
    L = res["ll"]; d1 = L["M2"] - max(L["M1"], L["M0"]); d2 = L["M4"] - L["M2"]; res["d1"], res["d2"] = d1, d2
    v = {"H210.1": "HELD" if d1 >= 0.10 else ("BROKEN" if L["M2"] <= L["M1"] else "NEITHER"),
         "H210.2": "HELD" if d2 >= 0.05 else ("BROKEN" if d2 <= 0.01 else "NEITHER"),
         "H210.3": "HELD" if rel <= 0.25 else ("BROKEN" if rel > 0.50 else "NEITHER"),
         "H210.4": "HELD" if gap <= 0.10 else ("BROKEN" if gap > 0.25 else "NEITHER")}
    res["verdicts"] = v; OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
