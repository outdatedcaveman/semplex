"""Spike 221 (pre-registered in SPIKE_221_REPORT.md): one beta across optimiser, width, activation; kernel term when lazy.

  python -m experiments.spike221 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from cerp import loglin
from experiments import spike139 as S139
from experiments import spike155 as S155
from experiments import spike210 as S210
from experiments import spike214 as S214
from experiments import spike215 as S215
from experiments import spike36 as S36

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike221_raw"
OUT = ROOT / "experiments" / "results" / "spike221.json"
BETA = 3.2557
FULL = (1 << 16) - 1
SETS = {**{f"S{i + 1}": S215.RAW / f"width_{w}.json" for i, w in enumerate(S215.WIDTHS)}, "S6": S214.RAW / "alpha_1.json",
        "L3": S214.RAW / "alpha_3.json", "L10": S214.RAW / "alpha_10.json", "L30": S214.RAW / "alpha_30.json"}


def relu_dictionary(ndir=2000):
    rng = np.random.default_rng(15_500); U = rng.standard_normal((ndir, 5)); U /= np.linalg.norm(U, axis=1, keepdims=True)
    XA = np.c_[S139.XS, np.ones(16)]
    return (np.concatenate([np.maximum(0, r * (XA @ U.T)) for r in S155.SCALES], 1),
            np.concatenate([np.full(ndir, r) for r in S155.SCALES]))


def run():
    RAW.mkdir(parents=True, exist_ok=True); T = json.loads((S139.RAW / "runs.json").read_text())["tasks"]
    if not (RAW / "relu_nets.json").exists():
        out, fit = S36.train(4, [(f, c) for f, c, _ in T], "relu", 10, 8, 0.03, 0.5, 22_110)
        (RAW / "relu_nets.json").write_text(json.dumps({"nets": S139.bits(out).tolist(), "fit": fit.tolist()}))
        print("relu fit", float(fit.mean()), flush=True)
    fp = RAW / "pn_relu.json"; P = json.loads(fp.read_text()) if fp.exists() else {}
    Phi, cost = relu_dictionary(); gs = sorted({c["g"] for r in json.loads((S210.RAW / "rows.json").read_text()) for c in r["comps"]})
    for t, g in enumerate([g for g in gs if str(g) not in P]):
        P[str(g)] = S155.lp_predict(g, FULL, Phi, cost)[1]
        if t % 200 == 0:
            fp.write_text(json.dumps(P)); print(t, flush=True)
    fp.write_text(json.dumps(P))


def attach(rows, pn):
    for r in rows:
        vals = [pn[c["g"]] for c in r["comps"] if pn.get(c["g"]) is not None]; top = max(vals) + 1
        for c in r["comps"]:
            c["P"] = float(pn[c["g"]]) if pn.get(c["g"]) is not None else float(top)
    return rows


def per_run(theta, G):
    return -loglin._terms(np.asarray(theta, float), G)[0] / sum(C.sum() for C, _ in G)


def evaluate(rows):
    S210.FEATS.update({"MP": lambda c, m: [-c.get("P", 0.0)], "MPK": lambda c, m: [-c.get("P", 0.0), -float(c["K"])]})
    Gp = S210.groups(rows, "MP", "nets"); Gpk = S210.groups(rows, "MPK", "nets"); G4 = S210.groups(rows, "M4", "nets")
    b = float(loglin.fit(Gp, 1)[0][0]); tpk = loglin.fit(Gpk, 2)[0]; t4 = loglin.fit(G4, 2)[0]
    return {"ll_frozen": per_run([BETA], Gp), "ll_refit": per_run([b], Gp), "beta_refit": b,
            "ll_pk": per_run(tpk, Gpk), "ll_m4": per_run(t4, G4), "theta_pk": tpk.tolist()}


def analyse():
    pn_t = {int(k): v for k, v in json.loads((S215.ROOT / "experiments" / "results" / "spike217_raw" / "pn.json").read_text()).items()}
    pn_r = {int(k): v for k, v in json.loads((RAW / "pn_relu.json").read_text()).items()}
    res = {"sets": {}}
    for name, path in SETS.items():
        res["sets"][name] = evaluate(attach(S215.rows_from(path), pn_t))
    res["sets"]["R"] = evaluate(attach(S215.rows_from(RAW / "relu_nets.json"), pn_r))
    for v in res["sets"].values():
        v["gain_K"] = v["ll_pk"] - v["ll_refit"]
    S = [res["sets"][f"S{i}"] for i in range(1, 7)]
    n_ok = sum(round(s["ll_refit"] - s["ll_frozen"], 6) <= 0.10 for s in S)
    bs = [s["beta_refit"] for s in S]; ratio = round(max(bs) / min(bs), 6)
    dR = round(res["sets"]["R"]["ll_refit"] - res["sets"]["R"]["ll_m4"], 6)
    g30 = round(res["sets"]["L30"]["gain_K"], 6); g1 = round(res["sets"]["S6"]["gain_K"], 6)
    res.update({"n_transfer_ok": int(n_ok), "beta_ratio": ratio, "relu_pn_minus_m4": dR, "gainK_alpha30": g30, "gainK_alpha1": g1})
    res["verdicts"] = {"H221.1": "HELD" if n_ok >= 5 else ("BROKEN" if n_ok <= 2 else "NEITHER"),
                       "H221.2": "HELD" if ratio <= 1.5 else ("BROKEN" if ratio > 2.5 else "NEITHER"),
                       "H221.3": "HELD" if dR >= 0.5 else ("BROKEN" if dR <= 0 else "NEITHER"),
                       "H221.4": "HELD" if (g30 >= 0.10 and g1 < 0.05) else ("BROKEN" if g30 <= g1 else "NEITHER")}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps({k: v for k, v in res.items() if k != "sets"}, indent=1))
    for k, v in res["sets"].items():
        print(k, {kk: (round(vv, 3) if isinstance(vv, float) else vv) for kk, vv in v.items() if kk != "theta_pk"})


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
