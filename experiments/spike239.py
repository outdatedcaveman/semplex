"""Spike 239: attained margin predicts beta (prospective). See SPIKE_239_REPORT.md."""
import json, pathlib, sys
import numpy as np
from experiments import spike139 as S139
from experiments import spike214 as S214
from experiments import spike238 as S238

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike239_raw"
OUT = ROOT / "experiments" / "results" / "spike239.json"
n, K, M, SEEDS, LR = 4, 16, 32, 10, 0.3
CHECKS = (1000, 4000, 16000); B0, B1 = 1.198, 0.988


def run():
    RAW.mkdir(parents=True, exist_ok=True); T = json.loads((S139.RAW / "runs.json").read_text())["tasks"]
    Y = np.array([[(f >> x) & 1 for x in range(K)] for f, _, _ in T for _ in range(SEEDS)], float)
    C = np.array([[(c >> x) & 1 for x in range(K)] for _, c, _ in T for _ in range(SEEDS)], float)
    B = len(Y); rng = np.random.default_rng(22_400)
    p = {"W1": rng.normal(0, 0.5, (B, M, n)), "b1": rng.normal(0, 0.5, (B, M)), "W2": rng.normal(0, 0.5, (B, M)), "b2": np.zeros(B)}
    _, _, g0 = S214.fwd(p); snaps = {}
    for t in range(1, CHECKS[-1] + 1):
        h, d, g = S214.fwd(p)
        dz = (S214.sig(g - g0) - Y) * C / C.sum(1, keepdims=True)
        gr = {"W2": np.einsum("bx,bxh->bh", dz, h), "b2": dz.sum(1)}
        dh = dz[:, :, None] * p["W2"][:, None, :] * d
        gr["W1"] = np.einsum("bxh,xn->bhn", dh, S214.XS); gr["b1"] = dh.sum(1)
        for k in p:
            p[k] = p[k] - LR * gr[k]
        if t in CHECKS:
            _, _, g = S214.fwd(p); z = g - g0; out = z >= 0; fit = ((out == Y.astype(bool)) | (C == 0)).all(1)
            mar = (2 * Y - 1) * z; mean = (mar * C).sum(1) / C.sum(1); mn = np.where(C > 0, mar, np.inf).min(1)
            snaps[t] = {"nets": S139.bits(out).tolist(), "fit": fit.tolist(), "m_mean": mean.tolist(), "m_min": mn.tolist()}
            print(t, round(float(fit.mean()), 3), float(np.median(mean[fit])), float(np.median(mn[fit])), flush=True)
    (RAW / "logistic.json").write_text(json.dumps(snaps))


def analyse():
    pn = {int(k): v for k, v in json.loads((ROOT / "experiments" / "results" / "spike217_raw" / "pn.json").read_text()).items()}
    S = json.loads((RAW / "logistic.json").read_text()); res = {"points": []}; e1 = []; e2 = []
    for t in CHECKS:
        s = S[str(t)]; f = np.array(s["fit"], bool); b = S238.beta(s, pn, f"l{t}")
        m1 = float(np.median(np.array(s["m_mean"])[f])); m2 = float(np.median(np.array(s["m_min"])[f]))
        p1 = B0 + B1 * np.log(m1); p2 = B0 + B1 * np.log(m2)
        e1.append(abs(p1 - b) / b); e2.append(abs(p2 - b) / b)
        res["points"].append({"step": t, "tau": LR * t, "beta_obs": b, "m_mean": m1, "m_min": m2, "pred_mean": float(p1), "pred_min": float(p2), "err_mean": e1[-1], "err_min": e2[-1]})
    r6 = lambda x: round(x, 6)
    V = lambda E: "HELD" if all(r6(e) <= 0.05 for e in E) else "BROKEN" if any(r6(e) > 0.15 for e in E) else "NEITHER"
    res["verdicts"] = {"H239.1": V(e1), "H239.2": V(e2)}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
