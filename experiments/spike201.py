"""Spike 201 (pre-registered in SPIKE_201_REPORT.md): does completion pass through a frequency phase before a meaning phase?

  python -m experiments.spike201 run K/N | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike109 as S109
from experiments import spike183 as S183

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike201_raw"
OUT = ROOT / "experiments" / "results" / "spike201.json"
STEPS, SNAPS = 3000, (30, 100, 300, 1000, 3000)


def train_snap(A, q, seed):
    import torch
    from experiments.spike60 import build
    Dl, O = S109.automaton(A); L = Dl.shape[0]; torch.manual_seed(seed); rng = np.random.default_rng(seed); mdl = build("gru", L, 1)
    def sample(B, T, r):
        X = r.integers(0, L, size=(B, T)); Y = np.zeros((B, T, 1), np.float32); M = np.ones((B, T, 1), np.float32); Qs = np.zeros((B, T), int)
        for b in range(B):
            s = A["s0"]
            for t in range(T):
                s = Dl[X[b, t]][s]; Y[b, t, 0] = O[s]; Qs[b, t] = s; M[b, t, 0] = 0.0 if s == q else 1.0
        return X, Y, M, Qs
    Xe, Ye, Me, Qe = sample(200, 30, np.random.default_rng(seed + 10 ** 6)); at = Qe == q
    opt = torch.optim.Adam(mdl.parameters(), lr=0.003); sch = torch.optim.lr_scheduler.CosineAnnealingLR(opt, STEPS); out = {}
    for step in range(1, STEPS + 1):
        X, Y, M, _ = sample(64, 30, rng)
        l = torch.nn.functional.binary_cross_entropy_with_logits(mdl(torch.tensor(X)), torch.tensor(Y), weight=torch.tensor(M), reduction="sum") / max(M.sum(), 1)
        opt.zero_grad(); l.backward(); opt.step(); sch.step()
        if step in SNAPS:
            with torch.no_grad():
                pred = (mdl(torch.tensor(Xe)) > 0).numpy()[..., 0]
            out[step] = {"frac_one": float(pred[at].mean()), "seen_acc": float((pred[~at] == Ye[..., 0][~at].astype(bool)).mean())}
    return out


def run(part="0/1"):
    import torch
    torch.set_num_threads(1); RAW.mkdir(parents=True, exist_ok=True); k0, K0 = map(int, part.split("/"))
    C = json.loads((S183.RAW / "cases.json").read_text())["cases"]
    for j, c in enumerate(C):
        f = RAW / f"case_{j}.json"
        if j % K0 != k0 or f.exists():
            continue
        r = {"j": j, "occam": c["occam"], "majority": c["majority"], "snaps": train_snap(c["A"], c["q"], 20_100 + j)}
        f.write_text(json.dumps(r)); print(j, r["snaps"][3000], flush=True)


def analyse():
    R = [json.loads(p.read_text()) for p in sorted(RAW.glob("case_*.json"))]; share = {}
    for t in SNAPS:
        ch = [(int(r["snaps"][str(t)]["frac_one"] > 0.5), r) for r in R]
        share[t] = {"majority": float(np.mean([c == r["majority"] for c, r in ch])), "occam": float(np.mean([c == r["occam"] for c, r in ch])),
                    "seen_acc": float(np.mean([r["snaps"][str(t)]["seen_acc"] for r in R]))}
    m300 = share[300]["majority"]; d = share[3000]["occam"] - share[300]["occam"]
    v = {"H201.1": "HELD" if m300 >= 0.6 else "BROKEN" if m300 <= 0.4 else "NEITHER", "H201.2": "HELD" if d >= 0.2 else "BROKEN" if d <= 0 else "NEITHER"}
    res = {"n": len(R), "share_by_step": share, "verdicts": v}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": lambda: run(sys.argv[2] if len(sys.argv) > 2 else "0/1"), "analyse": analyse}[sys.argv[1]]()
