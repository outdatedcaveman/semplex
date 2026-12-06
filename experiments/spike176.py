"""Spike 176 (pre-registered in SPIKE_176_REPORT.md): GRU completion of a hidden automaton state's output.

  python -m experiments.spike176 run K/N | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike109 as S109
from experiments import spike167 as S167
from experiments import spike87 as S87

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike176_raw"
OUT = ROOT / "experiments" / "results" / "spike176.json"
STEPS = 3000


def nclasses(Dl, O):
    k = S167.nerode(Dl, O); m = len(O); seen = set(); n = 0
    for a in range(m):
        if a in seen:
            continue
        n += 1
        for b in range(m):
            if np.isinf(k[a, b]):
                seen.add(b)
    return n


def cases():
    C = []
    for A in json.load(open(S87.PRED))["automata"]:
        Dl, O = S109.automaton(A); O = np.array(O)
        for q in range(len(O)):
            N = {}
            for c in (0, 1):
                O2 = O.copy(); O2[q] = c; N[c] = nclasses(Dl, O2)
            if N[0] != N[1]:
                pi = np.array(A["pi"], float); w = np.delete(pi, q); o = np.delete(O, q)
                maj = int((w * o).sum() >= (w * (1 - o)).sum())
                C.append({"A": A, "q": q, "true": int(O[q]), "N0": N[0], "N1": N[1], "occam": 0 if N[0] < N[1] else 1, "majority": maj})
    return C


def train_masked(A, q, seed):
    import torch
    from experiments.spike60 import build
    nn = torch.nn; Dl, O = S109.automaton(A); L = Dl.shape[0]
    torch.manual_seed(seed); rng = np.random.default_rng(seed); mdl = build("gru", L, 1)
    def sample(B, T, r):
        X = r.integers(0, L, size=(B, T)); Y = np.zeros((B, T, 1), np.float32); M = np.ones((B, T, 1), np.float32); Qs = np.zeros((B, T), int)
        for b in range(B):
            s = A["s0"]
            for t in range(T):
                s = Dl[X[b, t]][s]; Y[b, t, 0] = O[s]; Qs[b, t] = s; M[b, t, 0] = 0.0 if s == q else 1.0
        return X, Y, M, Qs
    opt = torch.optim.Adam(mdl.parameters(), lr=0.003); sch = torch.optim.lr_scheduler.CosineAnnealingLR(opt, STEPS)
    for _ in range(STEPS):
        X, Y, M, _ = sample(64, 30, rng)
        l = nn.functional.binary_cross_entropy_with_logits(mdl(torch.tensor(X)), torch.tensor(Y), weight=torch.tensor(M), reduction="sum") / max(M.sum(), 1)
        opt.zero_grad(); l.backward(); opt.step(); sch.step()
    with torch.no_grad():
        X, Y, M, Qs = sample(200, 30, np.random.default_rng(seed + 10 ** 6))
        pred = (mdl(torch.tensor(X)) > 0).numpy()[..., 0]
    at = Qs == q; seen_acc = float((pred[~at] == Y[..., 0][~at].astype(bool)).mean())
    return (int(pred[at].mean() > 0.5) if at.any() else None), float(pred[at].mean()) if at.any() else None, seen_acc


def run(part="0/1"):
    import torch
    torch.set_num_threads(1); RAW.mkdir(parents=True, exist_ok=True); k, K = map(int, part.split("/"))
    for j, c in enumerate(cases()):
        if j % K != k:
            continue
        f = RAW / f"{c['A']['id']}_{c['q']}.json"
        if f.exists():
            continue
        r = {"id": c["A"]["id"], "q": c["q"], "true": c["true"], "N0": c["N0"], "N1": c["N1"], "occam": c["occam"], "majority": c["majority"], "seeds": []}
        for s in range(2):
            comp, frac, acc = train_masked(c["A"], c["q"], 17_600 + 10 * c["A"]["id"] + c["q"] + s)
            r["seeds"].append({"completion": comp, "frac_one": frac, "seen_acc": acc})
        f.write_text(json.dumps(r)); print(r, flush=True)


def analyse():
    R = [json.loads(p.read_text()) for p in sorted(RAW.glob("*.json"))]
    cs = [(s["completion"], r["occam"], r["majority"]) for r in R for s in r["seeds"] if s["completion"] is not None]
    occ = float(np.mean([c == o for c, o, _ in cs])); dis = [(c, o) for c, o, m in cs if o != m]
    occ_dis = float(np.mean([c == o for c, o in dis])) if dis else None
    res = {"n_cases": len(R), "n_case_seeds": len(cs), "share_occam": occ, "n_disagree": len(dis), "share_occam_when_disagree": occ_dis,
           "share_true": float(np.mean([s["completion"] == r["true"] for r in R for s in r["seeds"] if s["completion"] is not None])),
           "mean_seen_acc": float(np.mean([s["seen_acc"] for r in R for s in r["seeds"]]))}
    res["verdicts"] = {"H176.1": "HELD" if occ >= 0.75 else "BROKEN" if occ <= 0.55 else "NEITHER",
                       "H176.2": "NO VERDICT" if len(dis) < 6 else "HELD" if occ_dis >= 0.65 else "BROKEN" if occ_dis <= 0.35 else "NEITHER"}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": lambda: run(sys.argv[2] if len(sys.argv) > 2 else "0/1"), "analyse": analyse}[sys.argv[1]]()
