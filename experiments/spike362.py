"""Spike 362 (pre-registered in SPIKE_362_REPORT.md): code priors with sharing (stack language) and with threshold gates.

TF: grammar E -> x_i (q=0.6) | NOT E | E AND E | E OR E | MAJ(E,E,E) (0.1 each), by population dynamics.
SL: postfix programs over {x1..x4, NOT, AND, OR, DUP, SWAP}, geometric length (stop 0.1, cap 40), valid iff no underflow and
    exactly one value left.
Validation: population dynamics on Spike 361's grammar (q=0.5) vs its exact prior, TV <= 0.02.
  python -m experiments.spike362 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike361 as S361

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "experiments" / "results" / "spike362.json"
CNT = ROOT / "experiments" / "results" / "spike362_counts.npy"
NF = 1 << 16
FULL = np.uint16(0xFFFF)
LEAF = np.array([sum(int(S361.PTS[x, i]) << x for x in range(16)) for i in range(4)], dtype=np.uint16)


def popdyn(probs, M=2_000_000, burn=80, acc=10, seed=0):
    """probs = (leaf, not, and, or, maj). Returns histogram counts over acc rounds."""
    rng = np.random.default_rng(seed)
    pool = LEAF[rng.integers(0, 4, M)]
    cnt = np.zeros(NF, np.int64)
    cp = np.cumsum(probs)
    for r in range(burn + acc):
        u = rng.random(M); kind = np.searchsorted(cp, u, side="right")
        a = pool[rng.integers(0, M, M)]; b = pool[rng.integers(0, M, M)]; c = pool[rng.integers(0, M, M)]
        new = LEAF[rng.integers(0, 4, M)]
        new = np.where(kind == 1, a ^ FULL, new)
        new = np.where(kind == 2, a & b, new)
        new = np.where(kind == 3, a | b, new)
        new = np.where(kind == 4, (a & b) | (b & c) | (a & c), new)
        pool = new.astype(np.uint16)
        if r >= burn:
            cnt += np.bincount(pool, minlength=NF)
    return cnt


def stack_counts(N=40_000_000, B=1_000_000, stop=0.1, cap=40, D=41, seed=1):
    rng = np.random.default_rng(seed); cnt = np.zeros(NF, np.int64); nvalid = 0
    for _ in range(N // B):
        L = np.minimum(rng.geometric(stop, B), cap)
        st = np.zeros((B, D), np.uint16); dep = np.zeros(B, np.int64); ok = np.ones(B, bool)
        ar = np.arange(B)
        for t in range(cap):
            act = ok & (t < L)
            if not act.any():
                break
            tok = rng.integers(0, 9, B)
            push = act & (tok < 4)
            idx = ar[push]; st[idx, dep[idx]] = LEAF[tok[idx]]; dep[idx] += 1
            un = act & ((tok == 4) | (tok == 7))            # NOT, DUP need depth >= 1
            bi = act & ((tok == 5) | (tok == 6) | (tok == 8))  # AND, OR, SWAP need depth >= 2
            ok &= ~(un & (dep < 1)); ok &= ~(bi & (dep < 2))
            m = un & ok & (tok == 4); i = ar[m]; st[i, dep[i] - 1] ^= FULL
            m = un & ok & (tok == 7); i = ar[m]; st[i, dep[i]] = st[i, dep[i] - 1]; dep[i] += 1
            for code, op in ((5, np.bitwise_and), (6, np.bitwise_or)):
                m = bi & ok & (tok == code); i = ar[m]
                st[i, dep[i] - 2] = op(st[i, dep[i] - 2], st[i, dep[i] - 1]); dep[i] -= 1
            m = bi & ok & (tok == 8); i = ar[m]
            x = st[i, dep[i] - 1].copy(); st[i, dep[i] - 1] = st[i, dep[i] - 2]; st[i, dep[i] - 2] = x
        val = ok & (dep == 1); nvalid += int(val.sum())
        cnt += np.bincount(st[val, 0], minlength=NF)
    return cnt, nvalid


def run():
    exact = np.load(S361.CODE)[0]
    v = popdyn((0.5, 0.5 / 3, 0.5 / 3, 0.5 / 3, 0.0), seed=2)
    tv = float(0.5 * np.abs(v / v.sum() - exact / exact.sum()).sum())
    tf = popdyn((0.6, 0.1, 0.1, 0.1, 0.1), seed=3)
    sl, nvalid = stack_counts()
    np.save(CNT, np.stack([tf, sl, v]))
    meta = {"validation_tv": tv, "sl_valid": nvalid, "tf_support": int((tf > 0).sum()), "sl_support": int((sl > 0).sum())}
    (OUT.parent / "spike362_meta.json").write_text(json.dumps(meta, indent=1)); print(json.dumps(meta, indent=1))


def analyse():
    tf, sl, _ = np.load(CNT).astype(float)
    meta = json.loads((OUT.parent / "spike362_meta.json").read_text())
    prior = np.load(S361.PRIOR).astype(float); f361 = np.load(S361.CODE)[0]; rows = json.loads(S361.ROWS.read_text())
    nr = sum(sum(r["nets"]) for r in rows)
    def norm_lp(vec, r, eps):
        p = np.array([vec[c["g"]] + eps for c in r["comps"]]); p /= p.sum(); return np.log(p)
    for r in rows:
        for key, vec, eps in (("lpn", prior, 1.0), ("tf", tf, 1.0), ("sl", sl, 1.0), ("f361", f361, 1e-300)):
            for c, a in zip(r["comps"], norm_lp(vec, r, eps)):
                c[key] = float(a)
    plug = lambda key: sum(float(np.dot(r["nets"], [c[key] for c in r["comps"]])) for r in rows) / nr
    P = {k: plug(k) for k in ("lpn", "tf", "sl", "f361")}
    TV = lambda c: [c["lpn"], -float(c["C"]), -float(c["K"]), -float(c["nv"])]
    H = {"TV": S361.heldout(rows, TV, 4)}
    for k in ("tf", "sl"):
        H[f"TV+{k}"] = S361.heldout(rows, lambda c, k=k: TV(c) + [c[k]], 5)
        H[f"{k}_tempered"] = S361.heldout(rows, lambda c, k=k: [c[k]], 1)
    negC = np.array([-c["C"] for r in rows for c in r["comps"]])
    rho = {k: float(np.corrcoef([c[k] for r in rows for c in r["comps"]], negC)[0, 1]) for k in ("tf", "sl")}
    valid = {k: rho[k] <= 0.95 for k in rho}
    tf_ok = meta["validation_tv"] <= 0.02
    d1 = P["lpn"] - max(P["tf"], P["sl"]); d2 = P["sl"] - P["f361"]; d3 = P["tf"] - P["f361"]
    d4 = max(H["TV+tf"] - H["TV"], H["TV+sl"] - H["TV"])
    v = lambda d, hi, lo: "HELD" if d >= hi else ("BROKEN" if d <= lo else "NEITHER")
    ver = {"H362.1": v(d1, 0.05, 0) if (valid["tf"] and valid["sl"] and tf_ok) else "NEITHER",
           "H362.2": v(d2, 0.1, 0) if valid["sl"] else "NEITHER",
           "H362.3": v(d3, 0.1, 0) if (valid["tf"] and tf_ok) else "NEITHER",
           "H362.4": v(d4, 0.02, 0.005) if (valid["tf"] and valid["sl"]) else "NEITHER"}
    res = {"meta": meta, "plugin": P, "uniform": float(np.log(1 / 16)), "heldout": H, "corr_logcode_negcost": rho,
           "d1": d1, "d2": d2, "d3": d3, "d4": d4, "verdicts": ver}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
