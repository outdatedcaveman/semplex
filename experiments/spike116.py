"""Spike 116 (pre-registered in SPIKE_116_REPORT.md): does the shared history-indexed refinement of the minimal
automaton (P237) shrink with longer training or weight decay?

  python -m experiments.spike116 run PART/K | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike109 as S109
from experiments import spike113 as S113
from experiments import spike87 as S87

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike116_raw"
OUT = ROOT / "experiments" / "results" / "spike116.json"
ARMS = {"long": (18000, 0.0), "wd": (6000, 0.1)}


def train(A, seed, steps, wd):
    import torch
    from experiments.spike60 import build
    nn = torch.nn; Dl, O = S109.automaton(A); L = Dl.shape[0]
    torch.manual_seed(seed); rng = np.random.default_rng(seed)
    mdl = build("gru", L, 1)
    opt = (torch.optim.AdamW(mdl.parameters(), lr=0.003, weight_decay=wd) if wd else torch.optim.Adam(mdl.parameters(), lr=0.003))
    sch = torch.optim.lr_scheduler.CosineAnnealingLR(opt, steps)
    def sample(B, T, r):
        X = r.integers(0, L, size=(B, T)); Y = np.zeros((B, T, 1), np.float32)
        for b in range(B):
            _, o = S109.roll(Dl, O, A["s0"], X[b]); Y[b, :, 0] = o
        return X, Y
    for _ in range(steps):
        X, Y = sample(64, 30, rng)
        loss = nn.functional.binary_cross_entropy_with_logits(mdl(torch.tensor(X)), torch.tensor(Y)); opt.zero_grad(); loss.backward(); opt.step(); sch.step()
    with torch.no_grad():
        X, Y = sample(500, 30, np.random.default_rng(seed + 10 ** 6))
        fit = float(((mdl(torch.tensor(X)) > 0).float() == torch.tensor(Y)).float().mean())
    return mdl, fit


def run(part="0/1"):
    import torch
    torch.set_num_threads(1); RAW.mkdir(parents=True, exist_ok=True)
    P = json.load(open(S87.PRED)); k, K = map(int, part.split("/"))
    for j, A in enumerate(P["automata"]):
        if j % K != k:
            continue
        pth = RAW / f"{A['id']}.json"
        if pth.exists():
            continue
        base = 10_900 + 10 * A["id"]; r = {"id": A["id"]}
        for arm, (steps, wd) in ARMS.items():
            ms, fits = {}, {}
            for name, off in (("gru_a", 0), ("gru_b", 1)):
                ms[name], fits[name] = train(A, base + off, steps, wd)
            Q, ctx, H = S113.states_and_hidden(A, ms, np.random.default_rng(11_300 + A["id"]))
            r[arm] = {"fit": fits, **S113.analyse_one(Q, ctx, H)}
        pth.write_text(json.dumps(r)); print(json.dumps(r), flush=True)


def analyse():
    R = [json.loads(p.read_text()) for p in sorted(RAW.glob("*.json"))]
    B = {json.loads(p.read_text())["id"]: json.loads(p.read_text()) for p in sorted(S113.RAW.glob("*.json"))}
    col = lambda r: float(np.mean([r["collapse_gru_a"], r["collapse_gru_b"]]))
    out = {"n_automata": len(R), "arms": {}}
    for arm in ARMS:
        ok = [r for r in R if min(r[arm]["fit"].values()) >= 0.99 and min(B[r["id"]]["fit"].values()) >= 0.99]
        ratios = [col(r[arm]) / max(col(B[r["id"]]), 1e-9) for r in ok]
        out["arms"][arm] = {"n": len(ok), "median_collapse": float(np.median([col(r[arm]) for r in ok])),
                            "median_collapse_baseline": float(np.median([col(B[r["id"]]) for r in ok])),
                            "median_ratio": float(np.median(ratios)), "median_resid_shared_R2": float(np.median([r[arm]["resid_shared_R2"] for r in ok])),
                            "median_ctx_share": float(np.median([np.mean([r[arm]["ctx_share_gru_a"], r[arm]["ctx_share_gru_b"]]) for r in ok]))}
    tri = lambda v: "HELD" if v <= 0.7 else "BROKEN" if v >= 1.0 else "NEITHER"
    A_ = out["arms"]
    out["verdicts"] = {"H116.1": tri(A_["long"]["median_ratio"]), "H116.2": tri(A_["wd"]["median_ratio"]),
                       "H116.3": "HELD" if min(a["median_resid_shared_R2"] for a in A_.values()) >= 0.5 else "BROKEN" if min(a["median_resid_shared_R2"] for a in A_.values()) <= 0.2 else "NEITHER"}
    OUT.write_text(json.dumps(out, indent=1)); print(json.dumps(out, indent=1))


if __name__ == "__main__":
    {"run": lambda: run(sys.argv[2] if len(sys.argv) > 2 else "0/1"), "analyse": analyse}[sys.argv[1]]()
