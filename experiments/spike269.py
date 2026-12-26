"""Spike 269: the soft Kan extension over the continuous dictionary (follows Spike 266). See SPIKE_269_REPORT.md."""
import json, pathlib, sys
import numpy as np
from experiments import spike139 as S139
from experiments import spike155 as S155
from experiments.spike266 import pairs

ROOT = pathlib.Path(__file__).resolve().parent.parent
RES = ROOT / "experiments" / "results"
RAW = RES / "spike269_raw"
OUT = RES / "spike269.json"
BETAS = (0.0, 0.25, 0.5, 1.0, 2.0, 4.0)
CHAINS, BURN, KEEP = 40, 150, 150
XA = np.c_[S139.XS, np.ones(16)]


def dictionaries():
    Pt, ct = S155.dictionary(100)                                   # tanh units, 4 scales, cost = scale
    rng = np.random.default_rng(26_901); U = rng.standard_normal((200, 5)); U /= np.linalg.norm(U, axis=1, keepdims=True)
    Pr, cr = np.maximum(XA @ U.T, 0.0), np.ones(200)                # ReLU units on the unit sphere, cost 1
    add_bias = lambda P, c: (np.c_[P, np.ones(16)], np.r_[c, 1.0])
    return {"tanh": add_bias(Pt, ct), "relu": add_bias(Pr, cr)}


def lp_start(t, Phi, cost, margin):
    from scipy.optimize import linprog
    y = np.array([2 * ((t >> x) & 1) - 1 for x in range(1, 16)], float); P = Phi[1:]; m = P.shape[1]
    r = linprog(np.r_[cost, cost], A_ub=-np.c_[y[:, None] * P, -y[:, None] * P], b_ub=-np.full(15, margin), bounds=(0, None), method="highs")
    return r.x[:m] - r.x[m:], float(r.fun)


def trunc_laplace(lo, hi, s, rng):
    u = rng.random(lo.shape); out = np.empty_like(lo)
    pos = lo >= 0; neg = hi <= 0; mid = ~(pos | neg)
    L, H = lo[pos], hi[pos]; out[pos] = L - s[pos] * np.log1p(-u[pos] * -np.expm1(-(H - L) / s[pos]))
    L, H = -hi[neg], -lo[neg]; out[neg] = -(L - s[neg] * np.log1p(-u[neg] * -np.expm1(-(H - L) / s[neg])))
    L, H, sm = lo[mid], hi[mid], s[mid]; Fl = 0.5 * np.exp(L / sm); Fh = 1 - 0.5 * np.exp(-H / sm); v = Fl + u[mid] * (Fh - Fl)
    out[mid] = np.where(v < 0.5, sm * np.log(2 * v), -sm * np.log(2 * (1 - v))); return out


def sample(tables, Phi, cost, beta, seed):
    """Gibbs sampler for a ~ Laplace(cost) restricted to margins >= beta on cells 1..15; returns P(z0 >= beta), P(z0 <= -beta)."""
    rng = np.random.default_rng(seed); T = len(tables); R = T * CHAINS; m = Phi.shape[1]
    Y = np.array([[2 * ((t >> x) & 1) - 1 for x in range(16)] for t in tables], float).repeat(CHAINS, 0); Y[:, 0] = 0
    A = np.stack([lp_start(t, Phi, cost, 1.001 * beta + 1e-3)[0] for t in tables]).repeat(CHAINS, 0)
    Z = A @ Phi.T; up = np.zeros(R); dn = np.zeros(R); big = 1e9
    for sweep in range(BURN + KEEP):
        Z = A @ Phi.T  # refresh to remove drift
        for j in rng.permutation(m):
            phi = Phi[:, j]; rest = Z - A[:, j:j + 1] * phi; coef = Y * phi; need = beta - Y * rest - 1e-9
            with np.errstate(divide="ignore", invalid="ignore"):
                bound = need / coef
            lo = np.where(coef > 1e-8, bound, -big).max(1); hi = np.where(coef < -1e-8, bound, big).min(1)
            hi = np.maximum(hi, lo)
            aj = trunc_laplace(lo, hi, np.full(R, 1.0 / cost[j]), rng); A[:, j] = aj; Z = rest + aj[:, None] * phi
        if sweep >= BURN:
            up += Z[:, 0] >= beta; dn += Z[:, 0] <= -beta
            if sweep == BURN + KEEP // 2 - 1:
                half = (up.copy(), dn.copy())
    hu = half[0].reshape(T, CHAINS).sum(1); hd = half[1].reshape(T, CHAINS).sum(1); fu = up.reshape(T, CHAINS).sum(1) - hu; fd = dn.reshape(T, CHAINS).sum(1) - hd
    sample.halves = (np.where(hu + hd > 0, hu / np.maximum(hu + hd, 1), 0.5), np.where(fu + fd > 0, fu / np.maximum(fu + fd, 1), 0.5))
    up = up.reshape(T, CHAINS).sum(1) / (KEEP * CHAINS); dn = dn.reshape(T, CHAINS).sum(1) / (KEEP * CHAINS)
    return up, dn


def tables():
    P = pairs(121301) + pairs(121302); return sorted({p[k] for p in P for k in ("a", "b")})


def run():
    RAW.mkdir(parents=True, exist_ok=True); D = dictionaries(); tabs = tables(); out = {"tables": tabs}
    for arm, (Phi, cost) in D.items():
        out[arm] = {"lp": [lp_start(t, Phi, cost, 1.0)[1] for t in tabs], "lp1": [lp_start(t + 1, Phi, cost, 1.0)[1] for t in tabs]}
        for i, beta in enumerate(BETAS):
            up, dn = sample(tabs, Phi, cost, beta, 26_910 + 10 * i + (arm == "relu"))
            out[arm][str(beta)] = {"up": up.tolist(), "dn": dn.tolist(), "half_gap": float(np.abs(sample.halves[0] - sample.halves[1]).mean())}; print(arm, beta, flush=True)
            (RAW / "samples.json").write_text(json.dumps(out))


def analyse():
    S = json.loads((RAW / "samples.json").read_text()); idx = {t: i for i, t in enumerate(S["tables"])}
    P1, P2 = pairs(121301), pairs(121302); res = {"n_select": len(P1), "n_test": len(P2), "mae_select": {}, "mae_test": {}, "beta_star": {}}
    def pred(arm, beta, t):
        d = S[arm][str(beta)]; u, v = d["up"][idx[t]], d["dn"][idx[t]]; return 0.5 if u + v == 0 else u / (u + v)
    mae = lambda arm, beta, PS: float(np.mean([abs((pred(arm, beta, p["b"]) - pred(arm, beta, p["a"])) - p[arm]) for p in PS]))
    ref266 = json.loads((RES / "spike266.json").read_text())
    for arm in ("tanh", "relu"):
        res["mae_select"][arm] = {str(b): mae(arm, b, P1) for b in BETAS}; res["mae_test"][arm] = {str(b): mae(arm, b, P2) for b in BETAS}
        res["beta_star"][arm] = min(BETAS, key=lambda b: res["mae_select"][arm][str(b)])
    r6 = lambda v: round(v, 6); gains, vs266 = {}, {}
    for arm in ("tanh", "relu"):
        t = res["mae_test"][arm]; best = t[str(res["beta_star"][arm])]
        gains[arm] = min(t[str(BETAS[0])], t[str(BETAS[-1])]) - best
        vs266[arm] = ref266["mae_test"][arm][str(ref266["beta_star"][arm])] - best
    bt, br = res["beta_star"]["tanh"], res["beta_star"]["relu"]
    res.update({"gain_over_ends": gains, "gain_over_spike266": vs266, "ref_test_codex": ref266["ref_test"],
                "verdicts": {"H269.1": "HELD" if all(r6(g) >= 0.005 for g in gains.values()) else "BROKEN" if any(g < 0 for g in gains.values()) else "NEITHER",
                             "H269.2": "HELD" if all(r6(g) >= 0.005 for g in vs266.values()) else "BROKEN" if all(g < 0 for g in vs266.values()) else "NEITHER",
                             "H269.3": "HELD" if bt < br else "BROKEN" if bt > br else "NEITHER"}})
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
