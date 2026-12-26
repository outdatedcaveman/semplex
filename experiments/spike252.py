"""Spike 252: directional convergence of the function as beta's state variable. See SPIKE_252_REPORT.md."""
import json, pathlib, sys
import numpy as np
from scipy.stats import spearmanr
from experiments import spike139 as S139
from experiments import spike214 as S214
from experiments import spike238 as S238
from experiments import spike240 as S240
from experiments import spike249 as S249

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike252_raw"
OUT = ROOT / "experiments" / "results" / "spike252.json"
n, K, M = 4, 16, 32
CHECKS = (2000, 4000, 8000, 16000); ARMS = ("U", "N2", "N4", "N8")


def run(arm):
    RAW.mkdir(parents=True, exist_ok=True); Y, C = S240.data(); B = len(Y); snaps = {}
    if arm == "U":
        rng = np.random.default_rng(22_400)
        p = {"W1": rng.normal(0, 0.5, (B, M, n)), "b1": rng.normal(0, 0.5, (B, M)), "W2": rng.normal(0, 0.5, (B, M)), "b2": np.zeros(B)}
        F = lambda: S214.fwd(p)
    else:
        s = float(arm[1:]); rng = np.random.default_rng(24_900)
        p = {"W1": rng.normal(0, 0.5, (B, M, n)), "b1": rng.normal(0, 0.5, (B, M)), "W2": rng.normal(0, 0.5, (B, M))}; S249.norm_(p)
        F = lambda: S249.fwd(p, s)
    _, _, g0 = F()
    for t in range(1, CHECKS[-1] + 1):
        h, d, g = F()
        dz = (S214.sig(g - g0) - Y) * C / C.sum(1, keepdims=True)
        if arm != "U":
            dz = dz * s
        gr = {"W2": np.einsum("bx,bxh->bh", dz, h)}
        if arm == "U":
            gr["b2"] = dz.sum(1)
        dh = dz[:, :, None] * p["W2"][:, None, :] * d
        gr["W1"] = np.einsum("bxh,xn->bhn", dh, S214.XS); gr["b1"] = dh.sum(1)
        for k in gr:
            p[k] = p[k] - 0.3 * gr[k]
        if arm != "U":
            S249.norm_(p)
        if t in CHECKS:
            _, _, g = F(); z = g - g0; out = z >= 0; fit = ((out == Y.astype(bool)) | (C == 0)).all(1)
            m = (((2 * Y - 1) * z) * C).sum(1) / C.sum(1)
            snaps[t] = {"nets": S139.bits(out).tolist(), "fit": fit.tolist(), "m_mean": m.tolist(), "z": z.astype(np.float32).round(4).tolist()}
            print(arm, t, round(float(fit.mean()), 3), flush=True)
    (RAW / f"{arm}.json").write_text(json.dumps(snaps))


def analyse():
    pn = {int(k): v for k, v in json.loads((ROOT / "experiments" / "results" / "spike217_raw" / "pn.json").read_text()).items()}
    pts = []
    for arm in ARMS:
        S = json.loads((RAW / f"{arm}.json").read_text())
        for t in CHECKS[1:]:
            a, b = np.array(S[str(t)]["z"]), np.array(S[str(t // 2)]["z"]); f = np.array(S[str(t)]["fit"], bool)
            cos = (a * b).sum(1) / (np.linalg.norm(a, axis=1) * np.linalg.norm(b, axis=1) + 1e-12)
            th = float(np.median(np.arccos(np.clip(cos[f], -1, 1)))); beta = S238.beta(S[str(t)], pn, f"a{arm}{t}")
            pts.append({"arm": arm, "t": t, "theta": th, "beta": beta, "m": float(np.median(np.array(S[str(t)]["m_mean"])[f])), "fit": float(f.mean())})
    lt = np.log([p["theta"] for p in pts]); bb = np.array([p["beta"] for p in pts]); rho = float(spearmanr(bb, lt).correlation)
    def loao(key):
        errs = {}
        for arm in ARMS:
            tr = [p for p in pts if p["arm"] != arm]; te = [p for p in pts if p["arm"] == arm]
            X = np.vstack([np.ones(len(tr)), np.log([p[key] for p in tr])]).T; c = np.linalg.lstsq(X, [p["beta"] for p in tr], rcond=None)[0]
            errs[arm] = float(np.mean([abs(c[0] + c[1] * np.log(p[key]) - p["beta"]) / p["beta"] for p in te]))
        return errs
    e_th, e_m = loao("theta"), loao("m"); r6 = lambda x: round(x, 6)
    res = {"points": pts, "rho_beta_logtheta": rho, "loao_theta": e_th, "loao_margin": e_m,
           "verdicts": {"H252.1": "HELD" if r6(rho) <= -0.80 else "BROKEN" if rho > -0.40 else "NEITHER",
                        "H252.2": "HELD" if all(r6(e) <= 0.10 for e in e_th.values()) else "BROKEN" if any(e > 0.25 for e in e_th.values()) else "NEITHER"}}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    run(sys.argv[2]) if sys.argv[1] == "run" else analyse()
