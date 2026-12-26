"""Spike 172 (pre-registered in SPIKE_172_REPORT.md): semantic metric vs syntactic residue over GRU training.

  python -m experiments.spike172 run K/N | analyse
"""
from __future__ import annotations

import copy
import json
import pathlib
import sys

import numpy as np

from experiments import spike109 as S109
from experiments import spike168 as S168
from experiments import spike169 as S169
from experiments import spike171 as S171
from experiments import spike87 as S87

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike172_raw"
OUT = ROOT / "experiments" / "results" / "spike172.json"
SNAPS = (100, 300, 1000, 3000, 6000)


def train_snapshots(A, seed):
    import torch
    from experiments.spike60 import build
    nn = torch.nn; Dl, O = S109.automaton(A); L = Dl.shape[0]
    torch.manual_seed(seed); rng = np.random.default_rng(seed); mdl = build("gru", L, 1)
    def sample(B, T, r):
        X = r.integers(0, L, size=(B, T)); Y = np.zeros((B, T, 1), np.float32)
        for b in range(B):
            _, o = S109.roll(Dl, O, A["s0"], X[b]); Y[b, :, 0] = o
        return X, Y
    opt = torch.optim.Adam(mdl.parameters(), lr=0.003); sch = torch.optim.lr_scheduler.CosineAnnealingLR(opt, 6000); snaps = {}
    for s in range(1, 6001):
        X, Y = sample(64, 30, rng)
        loss = nn.functional.binary_cross_entropy_with_logits(mdl(torch.tensor(X)), torch.tensor(Y)); opt.zero_grad(); loss.backward(); opt.step(); sch.step()
        if s in SNAPS:
            m2 = copy.deepcopy(mdl); m2.eval(); snaps[s] = m2
    return snaps


def centroid_D(A, mdl, seed):
    Hf, Qf, _, _, _ = S168.geometry(A, mdl, seed)
    return {int(q): Hf[Qf == q].mean(0) for q in np.unique(Qf)}


def run(part="0/1"):
    import torch
    torch.set_num_threads(1); RAW.mkdir(parents=True, exist_ok=True); k, K = map(int, part.split("/"))
    for j, A in enumerate(json.load(open(S87.PRED))["automata"]):
        if j % K != k or (RAW / f"{A['id']}.json").exists():
            continue
        sa = train_snapshots(A, 17_200 + A["id"]); sb = train_snapshots(A, 17_250 + A["id"]); r = {"id": A["id"], "steps": {}}
        for s in SNAPS:
            meas = S169.measures(A, sa[s], 16_800 + A["id"])
            ca = centroid_D(A, sa[s], 17_100 + A["id"]); cb = centroid_D(A, sb[s], 17_150 + A["id"])
            common = sorted(set(ca) & set(cb)); acc = None
            if len(common) >= 3:
                Da = np.array([[np.linalg.norm(ca[x] - ca[y]) for y in common] for x in common]); Db = np.array([[np.linalg.norm(cb[x] - cb[y]) for y in common] for x in common])
                if np.linalg.norm(Da) > 0 and np.linalg.norm(Db) > 0:
                    perm, _, _ = S171.exact_gw(Da / np.linalg.norm(Da), Db / np.linalg.norm(Db)); acc = float(np.mean([perm[i] == i for i in range(len(common))]))
            r["steps"][str(s)] = {**meas, "align_acc": acc}
        (RAW / f"{A['id']}.json").write_text(json.dumps(r)); print(A["id"], {s: (round(v["rho_sem"] or 0, 2), round(v["rho_within"] or 0, 2), v["align_acc"]) for s, v in r["steps"].items()}, flush=True)


def analyse():
    R = [json.loads(p.read_text()) for p in sorted(RAW.glob("*.json"))]
    early_sem = [r["steps"]["1000"]["rho_sem"] >= 0.8 * r["steps"]["6000"]["rho_sem"] for r in R
                 if r["steps"]["1000"]["rho_sem"] is not None and r["steps"]["6000"]["rho_sem"]]
    dw = [r["steps"]["6000"]["rho_within"] - r["steps"]["1000"]["rho_within"] for r in R
          if r["steps"]["6000"]["rho_within"] is not None and r["steps"]["1000"]["rho_within"] is not None]
    a1 = [r["steps"]["1000"]["align_acc"] for r in R if r["steps"]["1000"]["align_acc"] is not None]
    a6 = [r["steps"]["6000"]["align_acc"] for r in R if r["steps"]["6000"]["align_acc"] is not None]
    traj = {s: {m: float(np.median([r["steps"][str(s)][m] for r in R if r["steps"][str(s)][m] is not None])) for m in ("rho_sem", "rho_syn", "rho_within", "align_acc")} for s in SNAPS}
    res = {"n": len(R), "n_early_sem": int(sum(early_sem)), "n_sem_eligible": len(early_sem), "median_within_gain": float(np.median(dw)),
           "median_align_1000": float(np.median(a1)), "median_align_6000": float(np.median(a6)), "trajectory_medians": traj}
    v = {"H172.1": "HELD" if res["n_early_sem"] >= 12 else "BROKEN" if res["n_early_sem"] <= 8 else "NEITHER",
         "H172.2": "HELD" if res["median_within_gain"] >= 0.1 else "BROKEN" if res["median_within_gain"] <= 0 else "NEITHER"}
    q = res["median_align_1000"] / max(res["median_align_6000"], 1e-9)
    v["H172.3"] = "HELD" if q >= 0.8 else "BROKEN" if q <= 0.5 else "NEITHER"
    res["verdicts"] = v
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": lambda: run(sys.argv[2] if len(sys.argv) > 2 else "0/1"), "analyse": analyse}[sys.argv[1]]()
