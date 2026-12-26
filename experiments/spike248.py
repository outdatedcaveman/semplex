"""Spike 248: predict mechanism reuse from the edit cost on top of the pretrained function. See SPIKE_248_REPORT.md."""
import json, pathlib, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.optimize import linprog
from experiments import spike139 as S139
from experiments import spike155 as S155
from experiments import spike214 as S214
from experiments import spike232 as S232
from experiments import spike243 as S243
from experiments import spike246 as S246

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike248_raw"
OUT = ROOT / "experiments" / "results" / "spike248.json"
n, K, M, SEEDS, NS, NT = 4, 16, 32, 10, 5, 100
KS = (2, 6)
PHI, COST = S155.dictionary(1000)


def edit_cost(g, fA):
    y = np.array([2 * ((g >> x) & 1) - 1 for x in range(K)], float); m = PHI.shape[1]
    obj = np.concatenate([COST, COST, [0.0, 0.0]])
    A = -np.c_[y[:, None] * PHI, -y[:, None] * PHI, y, -y]
    res = linprog(obj, A_ub=A, b_ub=-(1 - y * fA), bounds=(0, None), method="highs")
    return float(res.fun) if res.status == 0 else None


def pretrain_outputs(k):
    D, _ = S246.setup(k)
    rep = lambda v: np.repeat(np.array(v), SEEDS, 0)
    YA = rep([[(d["A"] >> x) & 1 for x in range(K)] for d in D]).astype(float); B = len(YA); rng = np.random.default_rng(24_301)
    p = {"W1": rng.normal(0, 0.5, (B, M, n)), "b1": rng.normal(0, 0.5, (B, M)), "W2": rng.normal(0, 0.5, (B, M)), "b2": np.zeros(B)}
    p = S243.gd(p, YA, np.ones_like(YA), S243.STEPS); _, _, g = S214.fwd(p)
    return g  # (B, 16)


def job(args):
    i, j, fA, cands = args
    return i, j, [edit_cost(g, fA) for g in cands], [edit_cost(g, np.zeros(K)) for g in cands]


def run(k):
    k = int(k); RAW.mkdir(parents=True, exist_ok=True); D, rows = S246.setup(k); G = pretrain_outputs(k)
    jobs = [(i, j, G[i * SEEDS + j], [c["g"] for c in rows[i]["comps"]]) for i in range(NT) for j in range(NS)]
    out = {}
    with ProcessPoolExecutor(4) as ex:
        for t, (i, j, e, e0) in enumerate(ex.map(job, jobs, chunksize=8)):
            out[f"{i}_{j}"] = {"E": e, "E0": e0}
            if t % 100 == 0:
                print(k, t, flush=True)
    (RAW / f"costs_k{k}.json").write_text(json.dumps(out))


def analyse():
    res = {"ll": {}, "agree_obs": {}, "agree_pred": {}}; L = []
    for k in KS:
        D, rows = S246.setup(k); C = json.loads((RAW / f"costs_k{k}.json").read_text())
        A = json.loads((S246.RAW / f"reuse_k{k}.json").read_text()); obs = []
        for i in range(NT):
            held = [x for x in range(K) if not (D[i]["c"] >> x) & 1]; comps = [c["g"] for c in rows[i]["comps"]]
            for j in range(NS):
                if not A["fit"][i * SEEDS + j] or A["nets"][i * SEEDS + j] not in comps:
                    continue
                c = C[f"{i}_{j}"]; E = np.array([v if v is not None else np.nan for v in c["E"]]); E0 = np.array([v if v is not None else np.nan for v in c["E0"]])
                for arr in (E, E0):
                    arr[np.isnan(arr)] = np.nanmax(arr) * 1.5 if np.isfinite(np.nanmax(arr)) else 1e3
                cnt = np.zeros(len(comps)); cnt[comps.index(A["nets"][i * SEEDS + j])] = 1
                ham = np.array([bin(g ^ D[i]["gA"]).count("1") for g in comps], float)
                agr = np.array([np.mean([((g >> x) & 1) == ((D[i]["gA"] >> x) & 1) for x in held]) for g in comps])
                L.append({"task": i, "k": k, "cnt": cnt, "E": E, "PN": E0, "HAM": ham, "AGR": agr})
                obs.append(agr[cnt.argmax()])
        res["agree_obs"][f"k{k}"] = float(np.mean(obs))
    for nm, names in (("E", ["E"]), ("PN", ["PN"]), ("PN_HAM", ["PN", "HAM"])):
        res["ll"][nm] = S232.heldout(L, names, 1.0)[0]
    res["ll"]["U"] = float(np.mean([-np.log(len(r["cnt"])) for r in L]))
    # predicted agreement from the edit-cost law fitted on all nets (standardised feature, ridge 1)
    Z = np.concatenate([-r["E"] for r in L]); mu, sd = Z.mean(), Z.std() + 1e-12
    th = S232.ridge_fit([(r["cnt"], ((-r["E"] - mu) / sd)[:, None]) for r in L], 1, 1.0)[0]
    for k in KS:
        pr = []
        for r in L:
            if r["k"] != k:
                continue
            s = th * (-r["E"] - mu) / sd; p = np.exp(s - s.max()); p /= p.sum(); pr.append(float(p @ r["AGR"]))
        res["agree_pred"][f"k{k}"] = float(np.mean(pr))
    ll = res["ll"]; r6 = lambda x: round(x, 6)
    d1 = ll["E"] - ll["PN"]; d2 = ll["E"] - ll["PN_HAM"]; err = [abs(res["agree_pred"][f"k{k}"] - res["agree_obs"][f"k{k}"]) for k in KS]
    res.update({"d_E_PN": d1, "d_E_PNHAM": d2, "agree_err": err, "n_nets": len(L)})
    res["verdicts"] = {"H248.1": "HELD" if r6(d1) >= 0.50 else "BROKEN" if d1 < 0.10 else "NEITHER",
                       "H248.2": "HELD" if r6(d2) >= -0.10 else "BROKEN" if d2 < -0.50 else "NEITHER",
                       "H248.3": "HELD" if all(r6(e) <= 0.05 for e in err) else "BROKEN" if any(e > 0.15 for e in err) else "NEITHER"}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    run(sys.argv[2]) if sys.argv[1] == "run" else analyse()
