"""Spike 128 (pre-registered in SPIKE_128_REPORT.md): does adding one recurrent layer to a depth-4 transformer remove
its composition-depth limit (P245) while keeping the shared belief state (P233)?

  python -m experiments.spike128 run PART/K | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike109 as S109
from experiments import spike111 as S111
from experiments import spike114 as S114
from experiments import spike87 as S87

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike128_raw"
OUT = ROOT / "experiments" / "results" / "spike128.json"
REC = ROOT / "experiments" / "results" / "spike113_raw"
STEPS = 6000


def build_hybrid(L):
    import torch
    nn = torch.nn
    tf = S114.build_tf(L, 4)
    class H(nn.Module):
        def __init__(s):
            super().__init__(); s.tf = tf; s.r = nn.GRU(64, 64, batch_first=True); s.h = nn.Linear(64, 1)
        def hidden(s, X):
            return s.r(s.tf.hidden(X))[0]
        def forward(s, X):
            return s.h(s.hidden(X))
    return H()


def train(A, seed, hybrid):
    import torch
    nn = torch.nn; Dl, O = S109.automaton(A); L = Dl.shape[0]
    torch.manual_seed(seed); rng = np.random.default_rng(seed)
    mdl = build_hybrid(L) if hybrid else S114.build_tf(L, 4)
    opt = torch.optim.Adam(mdl.parameters(), lr=0.003); sch = torch.optim.lr_scheduler.CosineAnnealingLR(opt, STEPS)
    def sample(B, T, r):
        X = r.integers(0, L, size=(B, T)); Y = np.zeros((B, T, 1), np.float32)
        for b in range(B):
            _, o = S109.roll(Dl, O, A["s0"], X[b]); Y[b, :, 0] = o
        return X, Y
    for _ in range(STEPS):
        X, Y = sample(64, 30, rng)
        loss = nn.functional.binary_cross_entropy_with_logits(mdl(torch.tensor(X)), torch.tensor(Y)); opt.zero_grad(); loss.backward(); opt.step(); sch.step()
    with torch.no_grad():
        X, Y = sample(500, 30, np.random.default_rng(seed + 10 ** 6))
        err = ((mdl(torch.tensor(X)) > 0).float() != torch.tensor(Y)).float()[..., 0].numpy()
    return mdl, float(1 - err.mean()), err.mean(0).tolist()


def run(part="0/1"):
    import torch
    from experiments.spike60 import build
    torch.set_num_threads(1); RAW.mkdir(parents=True, exist_ok=True)
    P = json.load(open(S87.PRED)); k, K = map(int, part.split("/"))
    for j, A in enumerate(P["automata"]):
        if j % K != k:
            continue
        pth = RAW / f"{A['id']}.json"
        if pth.exists():
            continue
        Dl, _ = S109.automaton(A)
        rec = build("gru", Dl.shape[0], 1); rec.load_state_dict(torch.load(REC / f"{A['id']}_gru_a.pt")); rec.eval()
        seed = 10_900 + 10 * A["id"] + 3; r = {"id": A["id"]}
        for name, hy in (("tf4", False), ("hybrid", True)):
            mdl, fit, err = train(A, seed, hy)
            r[name] = {"fit": fit, "err_by_pos": err, "transfer": S111.transfer(A, rec, mdl, np.random.default_rng(12_800 + A["id"]))}
        pth.write_text(json.dumps(r)); print(A["id"], {n: (round(r[n]["fit"], 3), round(r[n]["transfer"]["rot"], 3)) for n in ("tf4", "hybrid")}, flush=True)


def analyse():
    R = [json.loads(p.read_text()) for p in sorted(RAW.glob("*.json"))]
    res = {"n_automata": len(R)}
    for nm in ("tf4", "hybrid"):
        e = np.mean([r[nm]["err_by_pos"] for r in R], 0)
        res[nm] = {"n_fit_099": sum(r[nm]["fit"] >= 0.99 for r in R), "mean_fit": float(np.mean([r[nm]["fit"] for r in R])),
                   "err_25_30": float(e[24:30].mean()),
                   "transfer": sum(r[nm]["transfer"]["rot"] * r[nm]["transfer"]["n_info"] for r in R) / sum(r[nm]["transfer"]["n_info"] for r in R)}
    h = res["hybrid"]
    res["verdicts"] = {"H128.1": "HELD" if h["n_fit_099"] >= 14 else "BROKEN" if h["n_fit_099"] <= res["tf4"]["n_fit_099"] else "NEITHER",
                       "H128.2": "HELD" if h["err_25_30"] <= 0.01 else "BROKEN" if h["err_25_30"] >= res["tf4"]["err_25_30"] else "NEITHER",
                       "H128.3": "HELD" if h["transfer"] >= 0.95 else "BROKEN" if h["transfer"] <= res["tf4"]["transfer"] else "NEITHER"}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": lambda: run(sys.argv[2] if len(sys.argv) > 2 else "0/1"), "analyse": analyse}[sys.argv[1]]()
