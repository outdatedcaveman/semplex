"""Spike 238: label smoothing caps beta (margin-flow dose-response). See SPIKE_238_REPORT.md."""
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
RAW = ROOT / "experiments" / "results" / "spike238_raw"
OUT = ROOT / "experiments" / "results" / "spike238.json"
n, K, M, SEEDS, LR = 4, 16, 32, 10, 0.3
CHECKS = (4000, 16000); EPS = (0.2, 0.05, 0.01)


def run(eps):
    RAW.mkdir(parents=True, exist_ok=True); T = json.loads((S139.RAW / "runs.json").read_text())["tasks"]
    Y = np.array([[(f >> x) & 1 for x in range(K)] for f, _, _ in T for _ in range(SEEDS)], float)
    C = np.array([[(c >> x) & 1 for x in range(K)] for _, c, _ in T for _ in range(SEEDS)], float)
    Ys = Y * (1 - eps) + eps / 2
    B = len(Y); rng = np.random.default_rng(22_400)
    p = {"W1": rng.normal(0, 0.5, (B, M, n)), "b1": rng.normal(0, 0.5, (B, M)), "W2": rng.normal(0, 0.5, (B, M)), "b2": np.zeros(B)}
    _, _, g0 = S214.fwd(p); snaps = {}
    for t in range(1, CHECKS[-1] + 1):
        h, d, g = S214.fwd(p)
        dz = (S214.sig(g - g0) - Ys) * C / C.sum(1, keepdims=True)
        gr = {"W2": np.einsum("bx,bxh->bh", dz, h), "b2": dz.sum(1)}
        dh = dz[:, :, None] * p["W2"][:, None, :] * d
        gr["W1"] = np.einsum("bxh,xn->bhn", dh, S214.XS); gr["b1"] = dh.sum(1)
        for k in p:
            p[k] = p[k] - LR * gr[k]
        if t in CHECKS:
            _, _, g = S214.fwd(p); out = (g - g0) >= 0; fit = ((out == Y.astype(bool)) | (C == 0)).all(1)
            snaps[t] = {"nets": S139.bits(out).tolist(), "fit": fit.tolist()}
            print(eps, t, round(float(fit.mean()), 3), flush=True)
    (RAW / f"eps{eps}.json").write_text(json.dumps(snaps))


def beta(s, pn, tag):
    tmp = RAW / f"_{tag}.json"; tmp.write_text(json.dumps({"nets": s["nets"], "fit": s["fit"]}))
    rows = S221.attach(S215.rows_from(tmp), pn); tmp.unlink()
    S210.FEATS["MP"] = lambda c, m: [-c.get("P", 0.0)]
    return float(loglin.fit(S210.groups(rows, "MP", "nets"), 1)[0][0])


def analyse():
    pn = {int(k): v for k, v in json.loads((ROOT / "experiments" / "results" / "spike217_raw" / "pn.json").read_text()).items()}
    ts, bs = S227.ref_curve(); ref = float(np.interp(np.log(16000), np.log(ts), bs)); res = {"beta": {}, "fit4k": {}, "ref_unsmoothed_16k": ref}
    for e in EPS:
        S = json.loads((RAW / f"eps{e}.json").read_text())
        res["beta"][str(e)] = {str(t): beta(S[str(t)], pn, f"{e}_{t}") for t in CHECKS}; res["fit4k"][str(e)] = float(np.mean(S["4000"]["fit"]))
    ok = min(res["fit4k"].values()) >= 0.5; b = {e: res["beta"][str(e)]["16000"] for e in EPS}; r6 = lambda x: round(x, 6)
    rise = res["beta"]["0.2"]["16000"] - res["beta"]["0.2"]["4000"]
    seq = [b[0.2], b[0.05], b[0.01], ref]; diffs = [seq[i + 1] - seq[i] for i in range(3)]
    nv = lambda s: "NO VERDICT" if not ok else s
    res.update({"rise_eps0.2": rise, "sequence_16k": seq, "ratio_eps0.2": b[0.2] / ref})
    res["verdicts"] = {"H238.1": nv("HELD" if r6(rise) <= 0.05 else "BROKEN" if r6(rise) >= 0.15 else "NEITHER"),
                       "H238.2": nv("HELD" if all(d > 0 for d in diffs) else "BROKEN" if any(r6(d) < -0.05 for d in diffs) else "NEITHER"),
                       "H238.3": nv("HELD" if r6(b[0.2] / ref) <= 0.85 else "BROKEN" if b[0.2] >= ref else "NEITHER")}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    run(float(sys.argv[2])) if sys.argv[1] == "run" else analyse()
