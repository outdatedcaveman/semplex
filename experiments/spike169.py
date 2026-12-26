"""Spike 169 (pre-registered in SPIKE_169_REPORT.md): Spike 167's geometry measures for LSTM, tanh-RNN and NextLat GRU.

  python -m experiments.spike169 run K/N | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np
from scipy.stats import spearmanr

from experiments import spike111 as S111
from experiments import spike118 as S118
from experiments import spike167 as S167
from experiments import spike168 as S168
from experiments import spike87 as S87

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike169_raw"
OUT = ROOT / "experiments" / "results" / "spike169.json"
GRU_REF = {"rho_sem": 0.8132204026909173, "rho_within": 0.4665588277527284}


def measures(A, mdl, rng_seed):
    Hf, Qf, X, Dl, O = S168.geometry(A, mdl, rng_seed); rng = np.random.default_rng(rng_seed + 1)
    k = S167.nerode(Dl, O); dsem = np.where(np.isinf(k), 0.0, 2.0 ** (-k))
    pos = [(b, t) for b in range(S168.N_SEQ) for t in range(S168.BURN, S168.T)]
    last = np.array([[X[b, t - j] for j in range(3)] for b, t in pos])
    I = rng.integers(0, len(pos), 5000); J = rng.integers(0, len(pos), 5000)
    hd = np.linalg.norm(Hf[I] - Hf[J], axis=1); sd = dsem[Qf[I], Qf[J]]; mis = (last[I] != last[J]).sum(1); same = Qf[I] == Qf[J]
    return {"rho_sem": float(spearmanr(hd, sd)[0]) if np.std(sd) > 0 else None, "rho_syn": float(spearmanr(hd, mis)[0]),
            "rho_within": float(spearmanr(hd[same], mis[same])[0]) if same.sum() > 50 and np.std(mis[same]) > 0 else None}


def run(part="0/1"):
    import torch
    torch.set_num_threads(1); RAW.mkdir(parents=True, exist_ok=True); k, K = map(int, part.split("/"))
    for j, A in enumerate(json.load(open(S87.PRED))["automata"]):
        if j % K != k or (RAW / f"{A['id']}.json").exists():
            continue
        r = {"id": A["id"]}
        for name in ("lstm", "rnn", "nextlat"):
            mdl, fit = S111.train_nextlat(A, 16_950 + A["id"]) if name == "nextlat" else S118.train(A, name, 16_900 + A["id"])
            mdl.eval(); r[name] = {"fit": float(fit), **measures(A, mdl, 16_800 + A["id"])}
        (RAW / f"{A['id']}.json").write_text(json.dumps(r)); print(r, flush=True)


def analyse():
    R = [json.loads(p.read_text()) for p in sorted(RAW.glob("*.json"))]; res = {"n_automata": len(R)}
    for nm in ("lstm", "rnn", "nextlat"):
        rs = [r[nm] for r in R]
        res[nm] = {"sem_gt_syn": int(sum(x["rho_sem"] is not None and x["rho_sem"] > x["rho_syn"] for x in rs)),
                   "median_rho_sem": float(np.median([x["rho_sem"] for x in rs if x["rho_sem"] is not None])),
                   "median_rho_syn": float(np.median([x["rho_syn"] for x in rs])),
                   "median_rho_within": float(np.median([x["rho_within"] for x in rs if x["rho_within"] is not None])),
                   "mean_fit": float(np.mean([x["fit"] for x in rs]))}
    L, N, Rn = res["lstm"], res["nextlat"], res["rnn"]
    res["verdicts"] = {"H169.1": "HELD" if min(L["sem_gt_syn"], N["sem_gt_syn"]) >= 12 else "BROKEN" if min(L["sem_gt_syn"], N["sem_gt_syn"]) <= 8 else "NEITHER",
                       "H169.2": "HELD" if Rn["median_rho_sem"] <= GRU_REF["rho_sem"] - 0.10 else "BROKEN" if Rn["median_rho_sem"] >= GRU_REF["rho_sem"] else "NEITHER",
                       "H169.3": "HELD" if N["median_rho_within"] <= GRU_REF["rho_within"] - 0.10 else "BROKEN" if N["median_rho_within"] >= GRU_REF["rho_within"] else "NEITHER"}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": lambda: run(sys.argv[2] if len(sys.argv) > 2 else "0/1"), "analyse": analyse}[sys.argv[1]]()
