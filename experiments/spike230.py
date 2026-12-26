"""Spike 230: transformer selection energy, multiscale smoothing vs permutation symmetry. See SPIKE_230_REPORT.md."""
import json, pathlib, sys
import numpy as np
from experiments import spike210 as S210
from experiments import spike221 as S221
from experiments import spike228 as S228

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "experiments" / "results" / "spike230.json"
n, K = 4, 16
HAM = np.array([[bin(a ^ b).count("1") for b in range(K)] for a in range(K)])
WT = np.array([bin(x).count("1") for x in range(K)])


def lab(g):
    return np.array([(g >> x) & 1 for x in range(K)])


def tvr(g, r):
    y = lab(g); return float(((y[:, None] != y[None, :]) & (HAM == r)).sum() / 2)


def sym(g):
    y = lab(g); return float(sum(min(y[WT == w].sum(), (1 - y[WT == w]).sum()) for w in range(n + 1)))


def feats():
    G = lambda c, f: f(c["g"]) if "g" in c else 0.0
    return {
        "L_0": lambda c, m: [0.0],
        "L_TV": lambda c, m: [-G(c, lambda g: tvr(g, 1))],
        "L_MS": lambda c, m: [-G(c, lambda g: tvr(g, r)) for r in range(1, 5)],
        "L_SYM": lambda c, m: [-G(c, sym), -G(c, lambda g: tvr(g, 1))],
        "L_ALL": lambda c, m: [-G(c, sym)] + [-G(c, lambda g: tvr(g, r)) for r in range(1, 5)] + [-c.get("P", 0.0)],
        "L_PN": lambda c, m: [-c.get("P", 0.0)],
        "L_PNSYM": lambda c, m: [-c.get("P", 0.0), -G(c, sym)],
    }


def rows():
    pn = {int(k): v for k, v in json.loads((ROOT / "experiments" / "results" / "spike217_raw" / "pn.json").read_text()).items()}
    tfj = json.loads((S228.RAW / "tf_nets.json").read_text())
    base = lambda: [r for r in S221.attach(json.loads((S210.RAW / "rows.json").read_text()), pn) if r["task"] < S228.NT]
    tf = base()
    for r in tf:
        i = r["task"]; idx = {c["g"]: t for t, c in enumerate(r["comps"])}; cnt = np.zeros(len(r["comps"]))
        for j in range(S228.SEEDS):
            g = tfj["nets"][i * S228.SEEDS + j]
            if tfj["fit"][i * S228.SEEDS + j] and g in idx:
                cnt[idx[g]] += 1
        r["nets"] = cnt.tolist()
    return tf, base()


def analyse():
    S210.FEATS.update(feats())
    tf, mlp = rows()
    L = {"transformer": {}, "mlp": {}}; TH = {"transformer": {}, "mlp": {}}
    for who, R in (("transformer", tf), ("mlp", mlp)):
        for f in ("L_0", "L_TV", "L_MS", "L_SYM", "L_ALL", "L_PN", "L_PNSYM"):
            L[who][f], TH[who][f] = S210.heldout(R, f)
    t, m = L["transformer"], L["mlp"]
    d1 = t["L_MS"] - t["L_TV"]; d2 = t["L_SYM"] - t["L_TV"]; d3 = m["L_PNSYM"] - m["L_PN"]; d4 = t["L_ALL"] - t["L_0"]
    r6 = lambda x: round(x, 6)
    v = {"H230.1": "HELD" if r6(d1) >= 0.10 else ("BROKEN" if d1 < 0.03 else "NEITHER"),
         "H230.2": "HELD" if r6(d2) >= 0.10 else ("BROKEN" if d2 < 0.03 else "NEITHER"),
         "H230.3": "HELD" if d3 < 0.05 else ("BROKEN" if r6(d3) >= 0.10 else "NEITHER"),
         "H230.4": "HELD" if r6(d4) >= 1.5 else ("BROKEN" if d4 < 1.2 else "NEITHER")}
    res = {"ll": L, "theta": TH, "d_MS_TV": d1, "d_SYM_TV": d2, "d_mlp_PNSYM_PN": d3, "d_tf_ALL_uniform": d4,
           "mlp_PN_uniform": m["L_PN"] - m["L_0"], "verdicts": v}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps({k: res[k] for k in res if k != "theta"}, indent=1))


if __name__ == "__main__":
    {"analyse": analyse}[sys.argv[1]]()
