"""Spike 183 (pre-registered in SPIKE_183_REPORT.md): completion when fewer meanings and the majority output conflict.

  python -m experiments.spike183 cases | run K/N | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike109 as S109
from experiments import spike176 as S176

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike183_raw"
OUT = ROOT / "experiments" / "results" / "spike183.json"
N_CASES, MARGIN = 30, 0.60


def stationary(Dl):
    m = Dl.shape[1]; P = np.zeros((m, m))
    for x in range(Dl.shape[0]):
        for q in range(m):
            P[q, Dl[x][q]] += 1 / Dl.shape[0]
    v = np.ones(m) / m
    for _ in range(2000):
        v = v @ P
    return v


def reachable_all(Dl, s0):
    seen = {s0}; fr = [s0]
    while fr:
        q = fr.pop()
        for x in range(Dl.shape[0]):
            if Dl[x][q] not in seen:
                seen.add(Dl[x][q]); fr.append(Dl[x][q])
    return len(seen) == Dl.shape[1]


def make_cases():
    rng = np.random.default_rng(18_300); C = []; tried = 0
    while len(C) < N_CASES and tried < 200_000:
        tried += 1; m = int(rng.integers(5, 8)); nl = int(rng.integers(2, 4))
        D = rng.integers(0, m, (nl, m)); O = rng.integers(0, 2, m)
        A = {"id": 1000 + tried, "D": D.tolist(), "out": O.tolist(), "s0": 0}
        Dl, _ = S109.automaton(A)
        if not reachable_all(Dl, 0) or S176.nclasses(Dl, O) != m:
            continue
        pi = stationary(Dl); A["pi"] = pi.tolist()
        for q in range(m):
            if pi[q] < 0.08:
                continue
            N = {}
            for c in (0, 1):
                O2 = O.copy(); O2[q] = c; N[c] = S176.nclasses(Dl, O2)
            if N[0] == N[1]:
                continue
            occam = 0 if N[0] < N[1] else 1; w = np.delete(pi, q); o = np.delete(O, q); share1 = float((w * o).sum() / w.sum())
            maj = int(share1 >= 0.5); marg = max(share1, 1 - share1)
            if occam != maj and marg >= MARGIN:
                C.append({"A": A, "q": q, "true": int(O[q]), "N0": N[0], "N1": N[1], "occam": occam, "majority": maj, "maj_share": marg}); break
    return C, tried


def cases():
    RAW.mkdir(parents=True, exist_ok=True); C, tried = make_cases()
    (RAW / "cases.json").write_text(json.dumps({"tried": tried, "cases": C})); print(len(C), "cases from", tried, "candidates")


def run(part="0/1"):
    import torch
    torch.set_num_threads(1); k, K = map(int, part.split("/")); C = json.loads((RAW / "cases.json").read_text())["cases"]
    for j, c in enumerate(C):
        if j % K != k:
            continue
        f = RAW / f"case_{j}.json"
        if f.exists():
            continue
        r = {k2: c[k2] for k2 in ("q", "true", "N0", "N1", "occam", "majority", "maj_share")}; r["id"] = c["A"]["id"]; r["seeds"] = []
        for s in range(2):
            comp, frac, acc = S176.train_masked(c["A"], c["q"], 18_310 + 10 * j + s)
            r["seeds"].append({"completion": comp, "frac_one": frac, "seen_acc": acc})
        f.write_text(json.dumps(r)); print(r, flush=True)


def analyse():
    R = [json.loads(p.read_text()) for p in sorted(RAW.glob("case_*.json"))]
    cs = [(s["completion"], r["occam"], r["true"]) for r in R for s in r["seeds"] if s["completion"] is not None and s["seen_acc"] >= 0.95]
    occ = float(np.mean([c == o for c, o, _ in cs])) if cs else None
    res = {"n_cases": len(R), "n_case_seeds": len(cs), "share_occam": occ, "share_true": float(np.mean([c == t for c, _, t in cs])) if cs else None,
           "n_true_is_occam": int(sum(o == t for _, o, t in cs)), "mean_seen_acc": float(np.mean([s["seen_acc"] for r in R for s in r["seeds"]]))}
    res["verdicts"] = {"H183.1": "NO VERDICT" if len(cs) < 30 else "HELD" if occ >= 0.65 else "BROKEN" if occ <= 0.35 else "NEITHER"}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"cases": cases, "run": lambda: run(sys.argv[2] if len(sys.argv) > 2 else "0/1"), "analyse": analyse}[sys.argv[1]]()
