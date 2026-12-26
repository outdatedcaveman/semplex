"""Spike 255: normalisation and the energy; min-degree interpolator rates. See SPIKE_255_REPORT.md."""
import json, pathlib, sys
import numpy as np
from experiments import spike210 as S210
from experiments import spike215 as S215
from experiments import spike221 as S221
from experiments import spike228 as S228
from experiments import spike230 as S230
from experiments import spike247 as S247
from experiments import spike252 as S252

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "experiments" / "results" / "spike255.json"
n, K = 4, 16
CHI = np.array([[(-1) ** bin(S & x).count("1") for x in range(K)] for S in range(K)])  # characters
DEG = np.array([bin(S).count("1") for S in range(K)])


def levels(g):
    f = np.array([1 - 2 * ((g >> x) & 1) for x in range(K)], float); fh = CHI @ f / K
    return [float((fh[DEG == k] ** 2).sum()) for k in range(n + 1)]


def mdi_set(comps):
    prof = {c: tuple(reversed(levels(c)[1:])) for c in comps}; best = min(prof.values())
    return {c for c, p in prof.items() if np.allclose(p, best)}


def analyse():
    pn = {int(k): v for k, v in json.loads((ROOT / "experiments" / "results" / "spike217_raw" / "pn.json").read_text()).items()}
    S210.FEATS.update(S230.feats()); res = {"delta": {}}
    for arm in S252.ARMS:
        snap = json.loads((S252.RAW / f"{arm}.json").read_text())["16000"]; tmp = S252.RAW / f"_{arm}_255.json"
        tmp.write_text(json.dumps({"nets": snap["nets"], "fit": snap["fit"]})); R = S221.attach(S215.rows_from(tmp), pn); tmp.unlink()
        lp, lt = S210.heldout(R, "L_PN")[0], S210.heldout(R, "L_TV")[0]
        res["delta"][arm] = {"ll_PN": lp, "ll_TV": lt, "delta": lp - lt}
    d = res["delta"]; d1 = d["U"]["delta"] - np.mean([d[a]["delta"] for a in ("N2", "N4", "N8")])
    tf, _ = S247.rows_for(S228.RAW / "tf_nets.json"); _, mlp = S230.rows()
    def rate(R):
        hit = tot = ch = 0.0
        for r in R:
            comps = [c["g"] for c in r["comps"]]; M = mdi_set(comps); cnt = np.array(r["nets"])
            hit += sum(cnt[t] for t, g in enumerate(comps) if g in M); tot += cnt.sum(); ch += len(M) / len(comps)
        return hit / tot, ch / len(R)
    rt, ct = rate(tf); rm, cm = rate(mlp); d2 = rt - rm; r6 = lambda x: round(x, 6)
    res.update({"d_U_minus_norm": float(d1), "mdi_tf": rt, "mdi_mlp": rm, "mdi_chance": ct, "d_mdi": d2,
                "verdicts": {"H255.1": "HELD" if r6(d1) >= 0.30 else "BROKEN" if d1 <= 0 else "NEITHER",
                             "H255.2": "HELD" if r6(d2) >= 0.05 else "BROKEN" if d2 <= 0 else "NEITHER"}})
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"analyse": analyse}[sys.argv[1]]()
