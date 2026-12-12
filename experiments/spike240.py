"""Spike 240: dense beta(margin) calibration; prospective test on Adam. See SPIKE_240_REPORT.md."""
import json, pathlib, sys
import numpy as np
from experiments import spike139 as S139
from experiments import spike214 as S214
from experiments import spike238 as S238

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike240_raw"
OUT = ROOT / "experiments" / "results" / "spike240.json"
n, K, M, SEEDS = 4, 16, 32, 10
EPS = (0.3, 0.1, 0.03, 0.01, 0.003, 0.001, 0.0003)


def data():
    T = json.loads((S139.RAW / "runs.json").read_text())["tasks"]
    Y = np.array([[(f >> x) & 1 for x in range(K)] for f, _, _ in T for _ in range(SEEDS)], float)
    C = np.array([[(c >> x) & 1 for x in range(K)] for _, c, _ in T for _ in range(SEEDS)], float)
    return Y, C


def train(eps, opt, checks, seed):
    Y, C = data(); Ys = Y * (1 - eps) + eps / 2; B = len(Y); rng = np.random.default_rng(seed)
    p = {"W1": rng.normal(0, 0.5, (B, M, n)), "b1": rng.normal(0, 0.5, (B, M)), "W2": rng.normal(0, 0.5, (B, M)), "b2": np.zeros(B)}
    mo = {k: np.zeros_like(v) for k, v in p.items()}; v2 = {k: np.zeros_like(v) for k, v in p.items()}
    _, _, g0 = S214.fwd(p); snaps = {}
    for t in range(1, checks[-1] + 1):
        h, d, g = S214.fwd(p)
        dz = (S214.sig(g - g0) - Ys) * C / C.sum(1, keepdims=True)
        gr = {"W2": np.einsum("bx,bxh->bh", dz, h), "b2": dz.sum(1)}
        dh = dz[:, :, None] * p["W2"][:, None, :] * d
        gr["W1"] = np.einsum("bxh,xn->bhn", dh, S214.XS); gr["b1"] = dh.sum(1)
        for k in p:
            if opt == "gd":
                p[k] = p[k] - 0.3 * gr[k]
            else:
                mo[k] = 0.9 * mo[k] + 0.1 * gr[k]; v2[k] = 0.999 * v2[k] + 0.001 * gr[k] ** 2
                p[k] = p[k] - 0.03 * (mo[k] / (1 - 0.9 ** t)) / (np.sqrt(v2[k] / (1 - 0.999 ** t)) + 1e-8)
        if t in checks:
            _, _, g = S214.fwd(p); z = g - g0; out = z >= 0; fit = ((out == Y.astype(bool)) | (C == 0)).all(1)
            m = (((2 * Y - 1) * z) * C).sum(1) / C.sum(1)
            snaps[t] = {"nets": S139.bits(out).tolist(), "fit": fit.tolist(), "m_mean": m.tolist()}
            print(opt, eps, t, round(float(fit.mean()), 3), float(np.median(m[fit])) if fit.any() else None, flush=True)
    return snaps


def run(arm):
    RAW.mkdir(parents=True, exist_ok=True)
    if arm == "adam":
        (RAW / "adam.json").write_text(json.dumps(train(0.0, "adam", (1000, 4000), 22_401)))
    else:
        e = float(arm); (RAW / f"eps{e}.json").write_text(json.dumps(train(e, "gd", (16000,), 22_400)))


def point(s, pn, tag):
    f = np.array(s["fit"], bool)
    return (S238.beta(s, pn, tag), float(np.median(np.array(s["m_mean"])[f]))) if f.mean() >= 0.5 else (None, None)


def analyse():
    pn = {int(k): v for k, v in json.loads((ROOT / "experiments" / "results" / "spike217_raw" / "pn.json").read_text()).items()}
    cal = []
    for e in EPS:
        b, m = point(json.loads((RAW / f"eps{e}.json").read_text())["16000"], pn, f"c{e}")
        if b is not None:
            cal.append({"eps": e, "beta": b, "m": m})
    res = {"calibration": cal}; r6 = lambda x: round(x, 6)
    if len(cal) < 5:
        res["verdicts"] = {"H240.1": "NO VERDICT"}
    x = np.log([c["m"] for c in cal]); y = np.array([c["beta"] for c in cal]); A = np.vstack([np.ones_like(x), x]).T
    a, b = np.linalg.lstsq(A, y, rcond=None)[0]; pred = a + b * x; r2 = 1 - ((y - pred) ** 2).sum() / ((y - y.mean()) ** 2).sum()
    resid = np.abs(pred - y) / y; res.update({"a": float(a), "b": float(b), "r2": float(r2), "max_resid": float(resid.max())})
    f = lambda m: a + b * np.log(m)
    AD = json.loads((RAW / "adam.json").read_text()); adam = []
    for t in ("1000", "4000"):
        bb, m = point(AD[t], pn, f"a{t}"); adam.append({"step": int(t), "beta": bb, "m": m, "pred": float(f(m)), "err": abs(f(m) - bb) / bb})
    G = json.loads((ROOT / "experiments" / "results" / "spike239.json").read_text())["points"]
    gd = [{"step": p["step"], "beta": p["beta_obs"], "m": p["m_mean"], "pred": float(f(p["m_mean"])), "err": abs(f(p["m_mean"]) - p["beta_obs"]) / p["beta_obs"]} for p in G]
    res.update({"adam": adam, "gd_retro": gd})
    V = lambda E: "HELD" if all(r6(e) <= 0.05 for e in E) else "BROKEN" if any(r6(e) > 0.15 for e in E) else "NEITHER"
    res.setdefault("verdicts", {})
    if "H240.1" not in res["verdicts"]:
        res["verdicts"]["H240.1"] = "HELD" if r6(r2) >= 0.95 and r6(resid.max()) <= 0.05 else "BROKEN" if r2 < 0.80 else "NEITHER"
    res["verdicts"]["H240.2"] = V([p["err"] for p in adam]); res["verdicts"]["H240.3"] = V([p["err"] for p in gd])
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    run(sys.argv[2]) if sys.argv[1] == "run" else analyse()
