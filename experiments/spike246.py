"""Spike 246: mechanism-reuse dose-response in conflict size. See SPIKE_246_REPORT.md."""
import json, pathlib, sys
import numpy as np
from experiments import spike139 as S139
from experiments import spike210 as S210
from experiments import spike214 as S214
from experiments import spike221 as S221
from experiments import spike232 as S232
from experiments import spike243 as S243

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike246_raw"
OUT = ROOT / "experiments" / "results" / "spike246.json"
n, K, M, SEEDS, NT = 4, 16, 32, 10, 100
KS = (1, 2, 4, 6)


def setup(k):
    rows = [r for r in json.loads((S210.RAW / "rows.json").read_text()) if r["task"] < NT]
    T = json.loads((S139.RAW / "runs.json").read_text())["tasks"][:NT]
    rg = np.random.default_rng(24_600); rf = np.random.default_rng(24_601 + k); D = []
    for (f, c, _), r in zip(T, rows):
        gA = int(r["comps"][int(rg.integers(0, len(r["comps"])))]["g"])
        seen = [x for x in range(K) if (c >> x) & 1]; flip = set(int(v) for v in rf.choice(seen, k, replace=False))
        A = 0
        for x in range(K):
            b = ((f >> x) & 1) if (c >> x) & 1 else ((gA >> x) & 1)
            A |= (b ^ (x in flip)) << x
        D.append({"f": f, "c": c, "gA": gA, "A": A})
    return D, rows


def run(k):
    k = int(k); D, _ = setup(k); RAW.mkdir(parents=True, exist_ok=True)
    rep = lambda v: np.repeat(np.array(v), SEEDS, 0)
    YB = rep([[(d["f"] >> x) & 1 for x in range(K)] for d in D]).astype(float); CB = rep([[(d["c"] >> x) & 1 for x in range(K)] for d in D]).astype(float)
    YA = rep([[(d["A"] >> x) & 1 for x in range(K)] for d in D]).astype(float); B = len(YB); rng = np.random.default_rng(24_301)
    p = {"W1": rng.normal(0, 0.5, (B, M, n)), "b1": rng.normal(0, 0.5, (B, M)), "W2": rng.normal(0, 0.5, (B, M)), "b2": np.zeros(B)}
    p = S243.gd(p, YA, np.ones_like(YA), S243.STEPS); p = S243.gd(p, YB, CB, S243.STEPS)
    _, _, g = S214.fwd(p); out = g >= 0; fit = ((out == YB.astype(bool)) | (CB == 0)).all(1)
    (RAW / f"reuse_k{k}.json").write_text(json.dumps({"nets": S139.bits(out).tolist(), "fit": fit.tolist()}))
    print("k", k, "fit", float(fit.mean()), flush=True)


def agree_and_rows(D, rows, A):
    nets, fit = A["nets"], A["fit"]; ag = []; L = []
    for i, (d, r) in enumerate(zip(D, rows)):
        held = [x for x in range(K) if not (d["c"] >> x) & 1]; idx = {c["g"]: t for t, c in enumerate(r["comps"])}; cnt = np.zeros(len(r["comps"]))
        for j in range(SEEDS):
            if fit[i * SEEDS + j]:
                g = nets[i * SEEDS + j]; ag.append(np.mean([((g >> x) & 1) == ((d["gA"] >> x) & 1) for x in held]))
                if g in idx:
                    cnt[idx[g]] += 1
        L.append({"task": i, "cnt": cnt, "PN": np.array([c.get("P", 0.0) for c in r["comps"]]),
                  "HAM": np.array([bin(c["g"] ^ d["gA"]).count("1") for c in r["comps"]], float)})
    return float(np.mean(ag)), L


def analyse():
    pn = {int(k): v for k, v in json.loads((ROOT / "experiments" / "results" / "spike217_raw" / "pn.json").read_text()).items()}
    res = {"agree": {}, "fit": {}, "d_ll": {}}
    D0, rows0 = setup(KS[0]); rows0 = S221.attach(rows0, pn)
    fresh = json.loads((S243.RAW / "fresh.json").read_text()); res["agree"]["fresh"], _ = agree_and_rows(D0, rows0, fresh); res["fit"]["fresh"] = float(np.mean(fresh["fit"]))
    for k in KS:
        D, rows = setup(k); rows = S221.attach(rows, pn); A = json.loads((RAW / f"reuse_k{k}.json").read_text())
        a, L = agree_and_rows(D, rows, A); res["agree"][f"k{k}"] = a; res["fit"][f"k{k}"] = float(np.mean(A["fit"]))
        res["d_ll"][f"k{k}"] = S232.heldout(L, ["PN", "HAM"], 1.0)[0] - S232.heldout(L, ["PN"], 1.0)[0]
    ok = min(res["fit"].values()) >= 0.5; a = [res["agree"][f"k{k}"] for k in KS]; r6 = lambda x: round(x, 6)
    diffs = [a[i + 1] - a[i] for i in range(3)]; d2 = a[-1] - res["agree"]["fresh"]; dl = list(res["d_ll"].values())
    nv = lambda s: "NO VERDICT" if not ok else s
    res["verdicts"] = {"H246.1": nv("HELD" if all(d < 0 for d in diffs) else "BROKEN" if any(r6(d) > 0.02 for d in diffs) else "NEITHER"),
                       "H246.2": nv("HELD" if r6(d2) >= 0.10 else "BROKEN" if d2 <= 0.02 else "NEITHER"),
                       "H246.3": nv("HELD" if all(r6(x) >= 0.10 for x in dl) else "BROKEN" if any(x < 0.03 for x in dl) else "NEITHER")}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    run(sys.argv[2]) if sys.argv[1] == "run" else analyse()
