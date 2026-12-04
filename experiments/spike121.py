"""Spike 121 (pre-registered in SPIKE_121_REPORT.md, commits 00cfca9 / 424bdea): does Plato's-Key transfer split by
symmetry partner? Synesism T4 bet B2. Reuses Spike 120's tasks and nets (no new training).

  python -m experiments.spike121 analyse

Maps (rot = centred Procrustes + one global scale; random; shuffled) are Spike 108's functions, imported unchanged.
Control-map randomness (not fixed in the pre-registration): rng 12_040 for run 1 and 12_140 for run 2.
"""
from __future__ import annotations

import json
import pathlib

import numpy as np

from experiments import spike108 as S108
from experiments import spike120 as S120

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "experiments" / "results" / "spike121.json"
CTRL_SEED = {1: 12_040, 2: 12_140}
STRATA = ("seen", "unseen", "fixed")


def readout(net, b, Hx):
    return (Hx @ net["W2"][b] + net["b2"][b]) >= 0


def collect(T, net, rng):
    """One record per (ordered pair, held-out disagreement input)."""
    recs = []
    for i, t in enumerate(T):
        ids = [i * S120.SEEDS + j for j in range(S120.SEEDS) if net["fit"][i * S120.SEEDS + j]]
        if len(ids) < 2:
            continue
        seen = np.array([(t["care"] >> x) & 1 for x in range(S120.K)], bool); held = ~seen
        stratum = {x: "seen" for x in t["partner_seen"]} | {x: "unseen" for x in t["partner_unseen"]} | {x: "fixed" for x in t["fixed_held"]}
        for a in ids:
            for b in ids:
                if a == b:
                    continue
                Xa, Xb = net["H"][a], net["H"][b]; da, db = net["out"][a], net["out"][b]
                rot = S108.procrustes(Xa[seen], Xb[seen]); rnd = S108.random_map(Xa[seen], Xb[seen], rng)
                perm = rng.permutation(np.where(seen)[0]); shf = S108.procrustes(Xa[seen], Xb[perm])
                y = {k: readout(net, b, f(Xa)) for k, f in (("rot", rot), ("random", rnd), ("shuffled", shf))}
                for x in np.where(held & (da != db))[0]:
                    recs.append({"task": i, "x": int(x), "stratum": stratum[int(x)], "margin": float(abs(net["z"][b][x])),
                                 **{k: bool(y[k][x] == da[x]) for k in y}})
    return recs


def rate(R, key):
    return float(np.mean([r[key] for r in R])) if R else None


def completion(T, net):
    """H121.3: fraction of fitted nets' answers on seen-partner held-out inputs that equal f."""
    hits = []
    for i, t in enumerate(T):
        for j in range(S120.SEEDS):
            b = i * S120.SEEDS + j
            if net["fit"][b]:
                hits += [bool(net["out"][b][x] == ((t["f"] >> x) & 1)) for x in t["partner_seen"]]
    return float(np.mean(hits)), len(hits)


def arm_stats(T, net, rng):
    R = collect(T, net, rng)
    by = {s: [r for r in R if r["stratum"] == s] for s in STRATA}
    st = {s: {"n": len(by[s]), **{k: rate(by[s], k) for k in ("rot", "random", "shuffled")}} for s in STRATA}
    scored = by["seen"] + by["unseen"]
    cuts = np.percentile([r["margin"] for r in scored], [100 / 3, 200 / 3]) if scored else [0, 0]
    terc = []
    for lo, hi in ((-np.inf, cuts[0]), (cuts[0], cuts[1]), (cuts[1], np.inf)):
        s_ = [r for r in by["seen"] if lo < r["margin"] <= hi]; u_ = [r for r in by["unseen"] if lo < r["margin"] <= hi]
        terc.append({"n_seen": len(s_), "n_unseen": len(u_), "gap": (rate(s_, "rot") - rate(u_, "rot")) if s_ and u_ else None})
    comp, ncomp = completion(T, net)
    Ts, Tu = st["seen"]["rot"], st["unseen"]["rot"]
    Cu = max(st["unseen"]["random"], st["unseen"]["shuffled"]) if by["unseen"] else None
    return {"strata": st, "T_s": Ts, "T_u": Tu, "C_u": Cu, "gap": (Ts - Tu) if Ts is not None and Tu is not None else None,
            "Tu_minus_Cu": (Tu - Cu) if Tu is not None and Cu is not None else None, "margin_cuts": [float(c) for c in cuts],
            "terciles": terc, "completion": comp, "n_completion": ncomp}


def core_verdict(a):
    if a["strata"]["seen"]["n"] < 100 or a["strata"]["unseen"]["n"] < 100:
        return "NEITHER (fewer than 100 disagreement inputs in a stratum)"
    if a["gap"] >= 0.15 and a["Tu_minus_Cu"] <= 0.05:
        return "HELD"
    if a["gap"] <= 0 or a["Tu_minus_Cu"] >= 0.15:
        return "BROKEN"
    return "NEITHER"


def analyse_run(r):
    T, nets = S120.load(r); rng = np.random.default_rng(CTRL_SEED[r])
    arms = {k: arm_stats(T, nets[k], rng) for k in S120.ARCHS}
    a, rr = arms["tanh8"], arms["relu32"]
    v1 = core_verdict(a)
    gaps = [t["gap"] for t in a["terciles"]]
    v2 = "HELD" if all(g is not None and g >= 0.10 for g in gaps) else "BROKEN" if sum(1 for g in gaps if g is not None and g <= 0) >= 2 else "NEITHER"
    v3 = "HELD" if a["completion"] >= 0.75 else "BROKEN" if a["completion"] <= 0.55 else "NEITHER"
    v4c = core_verdict(rr)
    v4 = "HELD" if v4c == "HELD" else "BROKEN" if rr["gap"] is not None and rr["gap"] <= 0 else "NEITHER"
    bet = "VOID (precondition H121.3 broken)" if v3 == "BROKEN" else v1
    return {"arms": arms, "verdicts": {"H121.1": v1, "H121.2": v2, "H121.3": v3, "H121.4": v4}, "bet_B2": bet}


def analyse():
    res = {}
    for r in (1, 2):
        if (S120.RAW / f"nets_run{r}_tanh8.npz").exists():
            res[f"run{r}"] = analyse_run(r)
    if "run1" in res and "run2" in res:
        b1, b2 = res["run1"]["bet_B2"], res["run2"]["bet_B2"]
        if b1.startswith("VOID") or b2.startswith("VOID"):
            res["replication_H121.1"] = "void run present (cannot replicate or contradict)"
        else:
            res["replication_H121.1"] = S120.replication(b1.split(" ")[0], b2.split(" ")[0])
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    analyse()
