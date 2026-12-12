"""Spike 260: Langevin gradient noise as selection temperature; error threshold. See SPIKE_260_REPORT.md."""
import json, pathlib, sys
import numpy as np
from experiments import spike139 as S139
from experiments import spike214 as S214
from experiments import spike238 as S238
from experiments import spike240 as S240

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike260_raw"
OUT = ROOT / "experiments" / "results" / "spike260.json"
n, K, M, LR = 4, 16, 32, 0.3
TS = (1e-5, 1e-4, 1e-3, 1e-2, 1e-1)


def run(T):
    T = float(T); RAW.mkdir(parents=True, exist_ok=True); Y, C = S240.data(); B = len(Y)
    rng = np.random.default_rng(22_400); nz = np.random.default_rng(26_000)
    p = {"W1": rng.normal(0, 0.5, (B, M, n)), "b1": rng.normal(0, 0.5, (B, M)), "W2": rng.normal(0, 0.5, (B, M)), "b2": np.zeros(B)}
    _, _, g0 = S214.fwd(p); sd = np.sqrt(2 * LR * T)
    for t in range(4000):
        h, d, g = S214.fwd(p); dz = (S214.sig(g - g0) - Y) * C / C.sum(1, keepdims=True)
        gr = {"W2": np.einsum("bx,bxh->bh", dz, h), "b2": dz.sum(1)}; dh = dz[:, :, None] * p["W2"][:, None, :] * d
        gr["W1"] = np.einsum("bxh,xn->bhn", dh, S214.XS); gr["b1"] = dh.sum(1)
        for k in p:
            p[k] = p[k] - LR * gr[k] + sd * nz.standard_normal(p[k].shape)
    _, _, g = S214.fwd(p); out = (g - g0) >= 0; fit = ((out == Y.astype(bool)) | (C == 0)).all(1)
    (RAW / f"T{T}.json").write_text(json.dumps({"nets": S139.bits(out).tolist(), "fit": fit.tolist()})); print(T, "fit", float(fit.mean()), flush=True)


def analyse():
    pn = {int(k): v for k, v in json.loads((ROOT / "experiments" / "results" / "spike217_raw" / "pn.json").read_text()).items()}
    pts = []
    for T in TS:
        s = json.loads((RAW / f"T{T}.json").read_text()); f = float(np.mean(s["fit"]))
        pts.append({"T": T, "fit": f, "beta": S238.beta(s, pn, f"T{T}") if f >= 0.5 else None})
    good = [p for p in pts if p["beta"] is not None]; r6 = lambda x: round(x, 6)
    if len(good) >= 3:
        diffs = [good[i + 1]["beta"] - good[i]["beta"] for i in range(len(good) - 1)]
        v1 = "HELD" if all(d < 0 for d in diffs) else "BROKEN" if any(r6(d) > 0.05 for d in diffs) else "NEITHER"
        sl = float(np.polyfit(np.log([p["T"] for p in good]), np.log([p["beta"] for p in good]), 1)[0])
    else:
        v1, sl = "NO VERDICT", None
    drops = [(pts[i]["fit"], pts[i + 1]["fit"]) for i in range(len(pts) - 1)]
    sharp = any(a >= 0.90 and b <= 0.50 for a, b in drops); never = min(p["fit"] for p in pts) >= 0.50; grad = all(a - b < 0.20 for a, b in drops)
    v2 = "HELD" if sharp else "BROKEN" if (never or grad) else "NEITHER"
    res = {"points": pts, "slope_logbeta_logT": sl, "verdicts": {"H260.1": v1, "H260.2": v2}}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    run(sys.argv[2]) if sys.argv[1] == "run" else analyse()
