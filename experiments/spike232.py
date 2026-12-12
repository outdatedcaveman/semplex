"""Spike 232: penalised refit of Spike 231's laws. See SPIKE_232_REPORT.md."""
import json, pathlib, sys
import numpy as np
from cerp import loglin
from experiments import spike231 as S

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "experiments" / "results" / "spike232.json"


def rows():
    T = S.tasks(); R = json.loads((S.RAW / "gru.json").read_text()); fit = np.array(R["fit"], bool); cont = np.array(R["cont"]); out = []
    for i, t in enumerate(T):
        cnt = np.zeros(256)
        for j in range(S.SEEDS):
            if fit[i * S.SEEDS + j]:
                cnt[cont[i * S.SEEDS + j]] += 1
        out.append({"task": i, "cnt": cnt, "FC": np.array([S.fc(S.word(t["prefix"], c)) for c in range(256)]),
                    "MK": np.array([S.mk(t["prefix"], c) for c in range(256)])})
    return out


def ridge_fit(G, k, lam):
    th = np.zeros(k)
    for _ in range(100):
        f, g, H = loglin._terms(th, G); f += 0.5 * lam * th @ th; g = g + lam * th; H = H + lam * np.eye(k)
        step = np.linalg.solve(H, g); t = 1.0
        while True:
            nt = th - t * step; nf = loglin._terms(nt, G)[0] + 0.5 * lam * nt @ nt
            if nf <= f + 1e-12 or t < 1e-8:
                break
            t /= 2
        if np.abs(nt - th).max() < 1e-10:
            th = nt; break
        th = nt
    return th


def heldout(R, names, lam):
    A = [r for r in R if r["task"] % 2 == 0 and r["cnt"].sum()]; B = [r for r in R if r["task"] % 2 == 1 and r["cnt"].sum()]; v = []; ths = []
    for fr, er in ((A, B), (B, A)):
        raw = lambda r: np.stack([-r[n] for n in names], 1)
        Z = np.concatenate([raw(r) for r in fr]); mu, sd = Z.mean(0), Z.std(0) + 1e-12
        G = [(r["cnt"], (raw(r) - mu) / sd) for r in fr]; Ge = [(r["cnt"], (raw(r) - mu) / sd) for r in er]
        th = ridge_fit(G, len(names), lam); ths.append(th.tolist())
        v.append(-loglin._terms(th, Ge)[0] / sum(c.sum() for c, _ in Ge))
    return float(np.mean(v)), ths


def analyse():
    R = rows(); res = {"ll": {}, "theta": {}}
    for lam in (0.1, 1.0, 10.0):
        for nm, names in (("MK", ["MK"]), ("FC", ["FC"]), ("BOTH", ["FC", "MK"])):
            res["ll"][f"{nm}@{lam}"], res["theta"][f"{nm}@{lam}"] = heldout(R, names, lam)
    ll = res["ll"]; r6 = lambda x: round(x, 6)
    v1 = lambda lam: (lambda d: "HELD" if r6(d) >= 0.10 else "BROKEN" if d < 0.03 else "NEITHER")(ll[f"BOTH@{lam}"] - ll[f"MK@{lam}"])
    d1 = ll["BOTH@1.0"] - ll["MK@1.0"]; d2 = ll["FC@1.0"] - ll["MK@1.0"]
    res.update({"d_BOTH_MK": d1, "d_FC_MK": d2, "h1_by_lambda": {str(l): v1(l) for l in (0.1, 1.0, 10.0)}})
    res["verdicts"] = {"H232.1": v1(1.0), "H232.2": "HELD" if r6(d2) >= -0.10 else "BROKEN" if d2 <= -0.50 else "NEITHER",
                       "H232.3": "HELD" if v1(0.1) == v1(1.0) == v1(10.0) else "BROKEN"}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps({k: res[k] for k in res if k != "theta"}, indent=1)); print(res["theta"]["BOTH@1.0"])


if __name__ == "__main__":
    {"analyse": analyse}[sys.argv[1]]()
