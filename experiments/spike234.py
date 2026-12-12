"""Spike 234: squared loss vs the margin flow (does beta freeze?). See SPIKE_234_REPORT.md."""
import json, pathlib, sys
import numpy as np
from cerp import loglin
from experiments import spike139 as S139
from experiments import spike210 as S210
from experiments import spike214 as S214
from experiments import spike215 as S215
from experiments import spike221 as S221
from experiments import spike227 as S227

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike234_raw"
OUT = ROOT / "experiments" / "results" / "spike234.json"
n, K, M, SEEDS, LR = 4, 16, 32, 10, 0.1
CHECKS = (1000, 4000, 16000)


def run():
    RAW.mkdir(parents=True, exist_ok=True); T = json.loads((S139.RAW / "runs.json").read_text())["tasks"]
    Y = np.array([[(f >> x) & 1 for x in range(K)] for f, _, _ in T for _ in range(SEEDS)], float)
    C = np.array([[(c >> x) & 1 for x in range(K)] for _, c, _ in T for _ in range(SEEDS)], float)
    B = len(Y); rng = np.random.default_rng(22_400)
    p = {"W1": rng.normal(0, 0.5, (B, M, n)), "b1": rng.normal(0, 0.5, (B, M)), "W2": rng.normal(0, 0.5, (B, M)), "b2": np.zeros(B)}
    _, _, g0 = S214.fwd(p); snaps = {}; tgt = 2 * Y - 1
    for t in range(1, CHECKS[-1] + 1):
        h, d, g = S214.fwd(p)
        dz = (g - g0 - tgt) * C / C.sum(1, keepdims=True)
        gr = {"W2": np.einsum("bx,bxh->bh", dz, h), "b2": dz.sum(1)}
        dh = dz[:, :, None] * p["W2"][:, None, :] * d
        gr["W1"] = np.einsum("bxh,xn->bhn", dh, S214.XS); gr["b1"] = dh.sum(1)
        for k in p:
            p[k] = p[k] - LR * gr[k]
        if t in CHECKS:
            _, _, g = S214.fwd(p); z = g - g0; out = z >= 0
            loss = float((0.5 * C * (z - tgt) ** 2).sum(1).mean() / C.sum(1).mean())
            fit = ((out == Y.astype(bool)) | (C == 0)).all(1)
            snaps[t] = {"nets": S139.bits(out).tolist(), "fit": fit.tolist(), "loss": loss}
            print(t, round(float(fit.mean()), 3), loss, flush=True)
            (RAW / "mse.partial.json").write_text(json.dumps(snaps))
    (RAW / "mse.json").write_text(json.dumps(snaps))


def analyse():
    pn = {int(k): v for k, v in json.loads((ROOT / "experiments" / "results" / "spike217_raw" / "pn.json").read_text()).items()}
    S = json.loads((RAW / "mse.json").read_text()); ts, bs = S227.ref_curve(); tau_ref = np.asarray(ts) * 0.3; res = {"points": []}
    for t in CHECKS:
        s = S[str(t)]; tmp = RAW / f"_{t}.json"; tmp.write_text(json.dumps({"nets": s["nets"], "fit": s["fit"]}))
        rows = S221.attach(S215.rows_from(tmp), pn); tmp.unlink()
        S210.FEATS["MP"] = lambda c, m: [-c.get("P", 0.0)]
        b = float(loglin.fit(S210.groups(rows, "MP", "nets"), 1)[0][0]); tau = LR * t
        bl = float(np.interp(np.log(tau), np.log(tau_ref), bs))
        res["points"].append({"step": t, "tau": tau, "fit": float(np.mean(s["fit"])), "loss": s["loss"], "beta_mse": b, "beta_logistic": bl})
    P = {p["tau"]: p for p in res["points"]}; ok = P[400.0]["fit"] >= 0.5
    rise = P[1600.0]["beta_mse"] - P[400.0]["beta_mse"]; ratio = P[1600.0]["beta_mse"] / P[1600.0]["beta_logistic"]
    res.update({"rise_mse": rise, "rise_logistic": P[1600.0]["beta_logistic"] - P[400.0]["beta_logistic"], "ratio_1600": ratio})
    r6 = lambda x: round(x, 6)
    res["verdicts"] = {"H234.1": "NO VERDICT" if not ok else ("HELD" if r6(rise) <= 0.05 else "BROKEN" if r6(rise) >= 0.15 else "NEITHER"),
                       "H234.2": "NO VERDICT" if not ok else ("HELD" if r6(ratio) <= 0.8 else "BROKEN" if ratio >= 1 else "NEITHER")}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
