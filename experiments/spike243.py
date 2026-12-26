"""Spike 243: subliminal completion via mechanism reuse. See SPIKE_243_REPORT.md."""
import json, pathlib, sys
import numpy as np
from experiments import spike139 as S139
from experiments import spike210 as S210
from experiments import spike214 as S214
from experiments import spike221 as S221
from experiments import spike232 as S232

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike243_raw"
OUT = ROOT / "experiments" / "results" / "spike243.json"
n, K, M, SEEDS, NT, STEPS, LR = 4, 16, 32, 10, 100, 4000, 0.3


def setup():
    rows = [r for r in json.loads((S210.RAW / "rows.json").read_text()) if r["task"] < NT]
    T = json.loads((S139.RAW / "runs.json").read_text())["tasks"][:NT]; rng = np.random.default_rng(24_300); D = []
    for (f, c, _), r in zip(T, rows):
        gA = int(r["comps"][int(rng.integers(0, len(r["comps"])))]["g"])
        seen = [x for x in range(K) if (c >> x) & 1]; flip = rng.choice(seen, 2, replace=False)
        A = 0
        for x in range(K):
            b = ((f >> x) & 1) if (c >> x) & 1 else ((gA >> x) & 1)
            if x in flip:
                b ^= 1
            A |= b << x
        D.append({"f": f, "c": c, "gA": gA, "A": A})
    return D, rows


def gd(p, Y, C, steps):
    for _ in range(steps):
        h, d, g = S214.fwd(p)
        dz = (S214.sig(g) - Y) * C / C.sum(1, keepdims=True)
        gr = {"W2": np.einsum("bx,bxh->bh", dz, h), "b2": dz.sum(1)}
        dh = dz[:, :, None] * p["W2"][:, None, :] * d
        gr["W1"] = np.einsum("bxh,xn->bhn", dh, S214.XS); gr["b1"] = dh.sum(1)
        for k in p:
            p[k] = p[k] - LR * gr[k]
    return p


def run(arm):
    D, _ = setup(); RAW.mkdir(parents=True, exist_ok=True)
    rep = lambda v: np.repeat(np.array(v), SEEDS, 0)
    YB = rep([[(d["f"] >> x) & 1 for x in range(K)] for d in D]).astype(float); CB = rep([[(d["c"] >> x) & 1 for x in range(K)] for d in D]).astype(float)
    YA = rep([[(d["A"] >> x) & 1 for x in range(K)] for d in D]).astype(float); B = len(YB); rng = np.random.default_rng(24_301)
    p = {"W1": rng.normal(0, 0.5, (B, M, n)), "b1": rng.normal(0, 0.5, (B, M)), "W2": rng.normal(0, 0.5, (B, M)), "b2": np.zeros(B)}
    if arm in ("reuse", "control"):
        p = gd(p, YA, np.ones_like(YA), STEPS)
        _, _, g = S214.fwd(p); print(arm, "pretrain fit", float(((g >= 0) == YA.astype(bool)).all(1).mean()), flush=True)
        if arm == "control":
            r2 = np.random.default_rng(24_302); p["W1"] = r2.normal(0, 0.5, (B, M, n)); p["b1"] = r2.normal(0, 0.5, (B, M))
    p = gd(p, YB, CB, STEPS)
    _, _, g = S214.fwd(p); out = g >= 0; fit = ((out == YB.astype(bool)) | (CB == 0)).all(1)
    (RAW / f"{arm}.json").write_text(json.dumps({"nets": S139.bits(out).tolist(), "fit": fit.tolist()}))
    print(arm, "fit", float(fit.mean()), flush=True)


def analyse():
    D, rows = setup(); pn = {int(k): v for k, v in json.loads((ROOT / "experiments" / "results" / "spike217_raw" / "pn.json").read_text()).items()}
    rows = S221.attach(rows, pn); res = {"agree": {}, "fit": {}}
    for arm in ("fresh", "reuse", "control"):
        A = json.loads((RAW / f"{arm}.json").read_text()); nets = A["nets"]; fit = A["fit"]; ag = []
        for i, d in enumerate(D):
            held = [x for x in range(K) if not (d["c"] >> x) & 1]
            for j in range(SEEDS):
                if fit[i * SEEDS + j]:
                    g = nets[i * SEEDS + j]; ag.append(np.mean([((g >> x) & 1) == ((d["gA"] >> x) & 1) for x in held]))
        res["agree"][arm] = float(np.mean(ag)); res["fit"][arm] = float(np.mean(fit))
        if arm == "reuse":
            L = []
            for i, (d, r) in enumerate(zip(D, rows)):
                idx = {c["g"]: t for t, c in enumerate(r["comps"])}; cnt = np.zeros(len(r["comps"]))
                for j in range(SEEDS):
                    if fit[i * SEEDS + j] and nets[i * SEEDS + j] in idx:
                        cnt[idx[nets[i * SEEDS + j]]] += 1
                L.append({"task": i, "cnt": cnt, "PN": np.array([c.get("P", 0.0) for c in r["comps"]]),
                          "HAM": np.array([bin(c["g"] ^ d["gA"]).count("1") for c in r["comps"]], float)})
            res["ll_PN"] = S232.heldout(L, ["PN"], 1.0)[0]; res["ll_PN_HAM"] = S232.heldout(L, ["PN", "HAM"], 1.0)[0]
    ok = min(res["fit"].values()) >= 0.5; a = res["agree"]; r6 = lambda x: round(x, 6)
    d1 = a["reuse"] - a["fresh"]; dc = a["control"] - a["fresh"]; drc = a["reuse"] - a["control"]; d3 = res["ll_PN_HAM"] - res["ll_PN"]
    nv = lambda s: "NO VERDICT" if not ok else s
    res.update({"d_reuse_fresh": d1, "d_control_fresh": dc, "d_reuse_control": drc, "d_ll_HAM": d3})
    res["verdicts"] = {"H243.1": nv("HELD" if r6(d1) >= 0.10 else "BROKEN" if d1 <= 0.02 else "NEITHER"),
                       "H243.2": nv("HELD" if dc <= 0.03 and r6(drc) >= 0.07 else "BROKEN" if dc >= d1 else "NEITHER"),
                       "H243.3": nv("HELD" if r6(d3) >= 0.10 else "BROKEN" if d3 < 0.03 else "NEITHER")}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    run(sys.argv[2]) if sys.argv[1] == "run" else analyse()
