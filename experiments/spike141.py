"""Spike 141 (pre-registered in SPIKE_141_REPORT.md): Spike 128's hybrid with an ungated tanh-RNN layer.

  python -m experiments.spike141 run K/N | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike109 as S109
from experiments import spike111 as S111
from experiments import spike114 as S114
from experiments import spike128 as S128
from experiments import spike87 as S87

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike141_raw"
OUT = ROOT / "experiments" / "results" / "spike141.json"


def build_rnn_hybrid(L):
    import torch
    nn = torch.nn
    tf = S114.build_tf(L, 4)
    class H(nn.Module):
        def __init__(s):
            super().__init__(); s.tf = tf; s.r = nn.RNN(64, 64, batch_first=True, nonlinearity="tanh"); s.h = nn.Linear(64, 1)
        def hidden(s, X):
            return s.r(s.tf.hidden(X))[0]
        def forward(s, X):
            return s.h(s.hidden(X))
    return H()


def run(part="0/1"):
    import torch
    from experiments.spike60 import build
    torch.set_num_threads(1); RAW.mkdir(parents=True, exist_ok=True)
    orig = S128.build_hybrid; S128.build_hybrid = build_rnn_hybrid   # same training loop, RNN top layer
    P = json.load(open(S87.PRED)); k, K = map(int, part.split("/"))
    for j, A in enumerate(P["automata"]):
        if j % K != k:
            continue
        pth = RAW / f"{A['id']}.json"
        if pth.exists():
            continue
        Dl, _ = S109.automaton(A)
        rec = build("gru", Dl.shape[0], 1); rec.load_state_dict(torch.load(S128.REC / f"{A['id']}_gru_a.pt")); rec.eval()
        seed = 10_900 + 10 * A["id"] + 3
        mdl, fit, err = S128.train(A, seed, True)
        r = {"id": A["id"], "hybrid_rnn": {"fit": fit, "err_by_pos": err, "transfer": S111.transfer(A, rec, mdl, np.random.default_rng(12_800 + A["id"]))}}
        pth.write_text(json.dumps(r)); print(A["id"], round(fit, 3), round(r["hybrid_rnn"]["transfer"]["rot"], 3), flush=True)
    S128.build_hybrid = orig


def analyse():
    R = {json.loads(p.read_text())["id"]: json.loads(p.read_text()) for p in RAW.glob("*.json")}
    B = {json.loads(p.read_text())["id"]: json.loads(p.read_text()) for p in S128.RAW.glob("*.json")}
    res = {"n_automata": len(R)}
    for nm, src in (("tf4", B), ("hybrid", B), ("hybrid_rnn", R)):
        rs = [src[i][nm] for i in R]
        e = np.mean([r["err_by_pos"] for r in rs], 0)
        res[nm] = {"n_fit_099": sum(r["fit"] >= 0.99 for r in rs), "mean_fit": float(np.mean([r["fit"] for r in rs])), "err_25_30": float(e[24:30].mean()),
                   "transfer": sum(r["transfer"]["rot"] * r["transfer"]["n_info"] for r in rs) / sum(r["transfer"]["n_info"] for r in rs)}
    h = res["hybrid_rnn"]
    res["verdicts"] = {"H141.1": "HELD" if h["n_fit_099"] >= 14 else "BROKEN" if h["n_fit_099"] <= 5 else "NEITHER",
                       "H141.2": "HELD" if h["err_25_30"] <= 0.01 else "BROKEN" if h["err_25_30"] >= 0.088 else "NEITHER",
                       "H141.3": "HELD" if h["transfer"] <= 0.90 else "BROKEN" if h["transfer"] >= 0.97 else "NEITHER"}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": lambda: run(sys.argv[2] if len(sys.argv) > 2 else "0/1"), "analyse": analyse}[sys.argv[1]]()
