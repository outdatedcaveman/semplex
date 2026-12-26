"""Spike 266: soft Kan extension between counting (beta=0) and minimising (beta->inf). See SPIKE_266_REPORT.md."""
from itertools import product
import json, pathlib, sys
import numpy as np
from cerp.atlas import ltfs

ROOT = pathlib.Path(__file__).resolve().parent.parent
RES = ROOT / "experiments" / "results"
RAW = RES / "spike266_raw"
OUT = RES / "spike266.json"
BETAS = (0.0, 0.125, 0.25, 0.5, 1.0, 2.0, 4.0, 8.0)
x = 2 * ((np.arange(16)[:, None] >> np.arange(4)) & 1) - 1


def soft_masses(beta):
    gates = np.array(sorted(ltfs(4)[0]), dtype=np.int64); g = gates[1:-1]
    params = np.array(list(product(range(-3, 4), repeat=5))); z = params[:, :4] @ x.T + params[:, 4:]
    powers = 1 << np.arange(16); cost = np.abs(params).sum(1); w = np.exp(-beta * cost)
    s = np.zeros(65536); np.add.at(s, (z > 0) @ powers, w); np.add.at(s, (z >= 0) @ powers, w)
    tick = s[g] + np.exp(-beta * 16.0)
    M = np.zeros(65536)
    for j, a in enumerate(g):
        for output in (g[:j] & a, g[:j] | a):
            np.add.at(M, output, tick[:j] * tick[j])
    M[gates] = 0
    return M


def pairs(n):
    rows = json.loads((RES / f"spike{n}.json").read_text())["tasks"]; out = []
    for a, b in zip(rows[::2], rows[1::2]):
        if min(r[arm]["fit"] for arm in ("tanh", "relu") for r in (a, b)) < 16:
            continue
        out.append({"a": a["table"], "b": b["table"], "P": b["P"] - a["P"],
                    **{arm: b[arm]["ones"] / b[arm]["fit"] - a[arm]["ones"] / a[arm]["fit"] for arm in ("tanh", "relu")}})
    return out


def run():
    RAW.mkdir(parents=True, exist_ok=True); tabs = {}
    for beta in BETAS:
        M = soft_masses(beta); tabs[str(beta)] = M
        print(beta, flush=True)
    np.savez(RAW / "masses.npz", **tabs)


def analyse():
    T = np.load(RAW / "masses.npz"); P1, P2 = pairs(121301), pairs(121302)
    pred = lambda M, t: M[t + 1] / (M[t] + M[t + 1])
    def mae(beta, PS, arm):
        M = T[str(beta)]; return float(np.mean([abs((pred(M, p["b"]) - pred(M, p["a"])) - p[arm]) for p in PS]))
    res = {"n_select": len(P1), "n_test": len(P2), "mae_select": {}, "mae_test": {}, "beta_star": {}}
    for arm in ("tanh", "relu"):
        res["mae_select"][arm] = {str(b): mae(b, P1, arm) for b in BETAS}; res["mae_test"][arm] = {str(b): mae(b, P2, arm) for b in BETAS}
        res["beta_star"][arm] = min(BETAS, key=lambda b: res["mae_select"][arm][str(b)])
        res.setdefault("ref_test", {})[arm] = {"P": float(np.mean([abs(p["P"] - p[arm]) for p in P2])), "Z": float(np.mean([abs(p[arm]) for p in P2]))}
    r6 = lambda v: round(v, 6); gains = {}
    for arm in ("tanh", "relu"):
        t = res["mae_test"][arm]; gains[arm] = min(t["0.0"], t["8.0"]) - t[str(res["beta_star"][arm])]
    bt, br = res["beta_star"]["tanh"], res["beta_star"]["relu"]
    res["gain_over_ends"] = gains
    res["verdicts"] = {"H266.1": "HELD" if all(r6(g) >= 0.005 for g in gains.values()) else "BROKEN" if any(g < 0 for g in gains.values()) else "NEITHER",
                       "H266.2": "HELD" if bt < br else "BROKEN" if bt > br else "NEITHER"}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
