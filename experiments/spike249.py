"""Spike 249: normalised nets with fixed output scale s. See SPIKE_249_REPORT.md."""
import json, pathlib, sys
import numpy as np
from experiments import spike139 as S139
from experiments import spike214 as S214
from experiments import spike238 as S238
from experiments import spike240 as S240

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike249_raw"
OUT = ROOT / "experiments" / "results" / "spike249.json"
n, K, M = 4, 16, 32
CHECKS = (4000, 16000); SS = (2.0, 4.0, 8.0); A0, A1 = 1.146, 1.072


def norm_(p):
    U = np.concatenate([p["W1"], p["b1"][:, :, None]], 2); U = 2 * U / np.linalg.norm(U, axis=2, keepdims=True)
    p["W1"], p["b1"] = U[:, :, :n], U[:, :, n]; p["W2"] = p["W2"] / np.linalg.norm(p["W2"], axis=1, keepdims=True)


def fwd(p, s):
    pre = np.einsum("bhn,xn->bxh", p["W1"], S214.XS) + p["b1"][:, None, :]; h = np.tanh(pre)
    return h, 1 - h * h, s * np.einsum("bxh,bh->bx", h, p["W2"])


def run(s):
    s = float(s); RAW.mkdir(parents=True, exist_ok=True); Y, C = S240.data(); B = len(Y); rng = np.random.default_rng(24_900)
    p = {"W1": rng.normal(0, 0.5, (B, M, n)), "b1": rng.normal(0, 0.5, (B, M)), "W2": rng.normal(0, 0.5, (B, M))}; norm_(p)
    _, _, g0 = fwd(p, s); snaps = {}
    for t in range(1, CHECKS[-1] + 1):
        h, d, g = fwd(p, s)
        dz = (S214.sig(g - g0) - Y) * C / C.sum(1, keepdims=True) * s
        gr = {"W2": np.einsum("bx,bxh->bh", dz, h)}; dh = dz[:, :, None] * p["W2"][:, None, :] * d
        gr["W1"] = np.einsum("bxh,xn->bhn", dh, S214.XS); gr["b1"] = dh.sum(1)
        for k in p:
            p[k] = p[k] - 0.3 * gr[k]
        norm_(p)
        if t in CHECKS:
            _, _, g = fwd(p, s); z = g - g0; out = z >= 0; fit = ((out == Y.astype(bool)) | (C == 0)).all(1)
            m = (((2 * Y - 1) * z) * C).sum(1) / C.sum(1)
            snaps[t] = {"nets": S139.bits(out).tolist(), "fit": fit.tolist(), "m_mean": m.tolist()}
            print(s, t, round(float(fit.mean()), 3), float(np.median(m[fit])) if fit.any() else None, flush=True)
    (RAW / f"s{s}.json").write_text(json.dumps(snaps))


def analyse():
    pn = {int(k): v for k, v in json.loads((ROOT / "experiments" / "results" / "spike217_raw" / "pn.json").read_text()).items()}
    res = {"arms": {}}
    for s in SS:
        S = json.loads((RAW / f"s{s}.json").read_text()); a = {}
        for t in CHECKS:
            sn = S[str(t)]; f = np.array(sn["fit"], bool)
            a[str(t)] = {"fit": float(f.mean()), "beta": S238.beta(sn, pn, f"n{s}_{t}") if f.mean() >= 0.5 else None,
                         "m": float(np.median(np.array(sn["m_mean"])[f])) if f.any() else None}
        res["arms"][str(s)] = a
    ok_arms = [s for s in SS if res["arms"][str(s)]["16000"]["fit"] >= 0.5 and res["arms"][str(s)]["4000"]["beta"] is not None]
    r6 = lambda x: round(x, 6)
    if len(ok_arms) < 2:
        res["verdicts"] = {f"H249.{i}": "NO VERDICT" for i in (1, 2, 3)}
    else:
        A = res["arms"]; rise = [abs(A[str(s)]["16000"]["beta"] - A[str(s)]["4000"]["beta"]) for s in ok_arms]
        b = [A[str(s)]["16000"]["beta"] for s in ok_arms]; diffs = [b[i + 1] - b[i] for i in range(len(b) - 1)]
        err = [abs(A0 + A1 * np.log(A[str(s)]["16000"]["m"]) - A[str(s)]["16000"]["beta"]) / A[str(s)]["16000"]["beta"] for s in ok_arms]
        res.update({"ok_arms": ok_arms, "rise": rise, "err": [float(e) for e in err]})
        res["verdicts"] = {"H249.1": "HELD" if all(r6(x) <= 0.05 for x in rise) else "BROKEN" if any(x > 0.15 for x in rise) else "NEITHER",
                           "H249.2": "HELD" if all(d > 0 for d in diffs) else "BROKEN" if any(r6(d) < -0.05 for d in diffs) else "NEITHER",
                           "H249.3": "HELD" if all(r6(e) <= 0.10 for e in err) else "BROKEN" if any(e > 0.25 for e in err) else "NEITHER"}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    run(sys.argv[2]) if sys.argv[1] == "run" else analyse()
