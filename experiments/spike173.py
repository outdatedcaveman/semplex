"""Spike 173 (pre-registered in SPIKE_173_REPORT.md): in-context Nerode geometry in Olmicro-275M across pretraining.

  python -m experiments.spike173 run | analyse
Requires network access to huggingface.co and runs the model's published code (trust_remote_code), approved 2026-12-06.
HF_HOME should point to a scratch directory; each revision's weights are removed from that cache after use (re-downloadable).
"""
from __future__ import annotations

import json
import os
import pathlib
import shutil
import sys

import numpy as np
from scipy.stats import spearmanr

from experiments import spike109 as S109
from experiments import spike167 as S167
from experiments import spike87 as S87

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike173_raw"
OUT = ROOT / "experiments" / "results" / "spike173.json"
REPO = "allenai/olmicro-275m-base"
REVS = ("stage1-step0000000", "stage1-step0002000", "stage1-step0010000", "stage1-step0161186", "main")
IDS = (20, 95, 254, 74, 205, 194, 233, 256)
LET = (264, 293, 272, 294); OUTT = (865, 379)
NSEQ, STEPS, START = 16, 80, 20


def prompts(A):
    Dl, O = S109.automaton(A); L = Dl.shape[0]; rng = np.random.default_rng(17_300 + A["id"])
    X = rng.integers(0, L, size=(NSEQ, STEPS)); Q = np.zeros((NSEQ, STEPS), int); toks = np.zeros((NSEQ, 2 * STEPS), int)
    for b in range(NSEQ):
        q = A["s0"]
        for t in range(STEPS):
            q = Dl[X[b, t]][q]; Q[b, t] = q; toks[b, 2 * t] = LET[X[b, t]]; toks[b, 2 * t + 1] = OUTT[int(O[q])]
    return X, Q, toks, Dl, np.array(O)


def geometry(Hf, Qf, last, Dl, O, rng):
    k = S167.nerode(Dl, O); dsem = np.where(np.isinf(k), 0.0, 2.0 ** (-k))
    I = rng.integers(0, len(Qf), 5000); J = rng.integers(0, len(Qf), 5000)
    hd = np.linalg.norm(Hf[I] - Hf[J], axis=1); sd = dsem[Qf[I], Qf[J]]; mis = (last[I] != last[J]).sum(1); same = Qf[I] == Qf[J]
    return {"rho_sem": float(spearmanr(hd, sd)[0]) if np.std(sd) > 0 else None, "rho_syn": float(spearmanr(hd, mis)[0]),
            "rho_within": float(spearmanr(hd[same], mis[same])[0]) if same.sum() > 50 and np.std(mis[same]) > 0 else None}


def run():
    import torch
    from transformers import AutoModelForCausalLM
    torch.set_num_threads(4); RAW.mkdir(parents=True, exist_ok=True)
    autos = {A["id"]: A for A in json.load(open(S87.PRED))["automata"] if A["id"] in IDS}
    for rev in REVS:
        if all((RAW / f"{rev}_{i}.json").exists() for i in IDS):
            continue
        m = AutoModelForCausalLM.from_pretrained(REPO, revision=rev, trust_remote_code=True, dtype=torch.float32); m.eval()
        for i in IDS:
            f = RAW / f"{rev}_{i}.json"
            if f.exists():
                continue
            X, Q, toks, Dl, O = prompts(autos[i])
            with torch.no_grad():
                out = m(torch.tensor(toks), output_hidden_states=True)
            pos = [2 * t for t in range(START, STEPS)]
            logits = out.logits[:, pos, :][:, :, list(OUTT)].numpy()
            acc = float(np.mean((logits[:, :, 1] > logits[:, :, 0]) == O[Q[:, START:]].astype(bool)))
            Qf = Q[:, START:].ravel(); last = np.stack([X[:, START - j:STEPS - j] for j in range(3)], -1).reshape(-1, 3)
            r = {"rev": rev, "id": i, "icl_acc": acc}
            for nm, li in (("mid", 5), ("last", len(out.hidden_states) - 1)):
                Hf = out.hidden_states[li][:, pos, :].reshape(-1, out.hidden_states[li].shape[-1]).numpy()
                r[nm] = geometry(Hf, Qf, last, Dl, O, np.random.default_rng(17_350 + i))
            f.write_text(json.dumps(r)); print(r, flush=True)
        del m
        hub = pathlib.Path(os.environ.get("HF_HOME", pathlib.Path.home() / ".cache" / "huggingface")) / "hub" / "models--allenai--olmicro-275m-base" / "blobs"
        if hub.exists():
            for b in hub.iterdir():
                if b.stat().st_size > 50_000_000:
                    b.unlink()


def analyse():
    R = [json.loads(p.read_text()) for p in sorted(RAW.glob("*.json"))]; by = {(r["rev"], r["id"]): r for r in R}
    def n_sem(rev):
        return sum(1 for i in IDS if (rev, i) in by and by[(rev, i)]["mid"]["rho_sem"] is not None and by[(rev, i)]["mid"]["rho_sem"] > by[(rev, i)]["mid"]["rho_syn"])
    traj = {rev: {"n_sem_gt_syn_mid": n_sem(rev),
                  "median_rho_sem_mid": float(np.median([by[(rev, i)]["mid"]["rho_sem"] for i in IDS if (rev, i) in by and by[(rev, i)]["mid"]["rho_sem"] is not None])),
                  "median_rho_syn_mid": float(np.median([by[(rev, i)]["mid"]["rho_syn"] for i in IDS if (rev, i) in by])),
                  "median_icl_acc": float(np.median([by[(rev, i)]["icl_acc"] for i in IDS if (rev, i) in by]))} for rev in REVS}
    cells = [(r["mid"]["rho_sem"] - r["mid"]["rho_syn"], r["icl_acc"]) for r in R if r["mid"]["rho_sem"] is not None]
    rho = float(spearmanr([a for a, _ in cells], [b for _, b in cells])[0])
    res = {"n_cells": len(R), "trajectory": traj, "rho_margin_icl": rho}
    fin, ini = traj["main"]["n_sem_gt_syn_mid"], traj["stage1-step0000000"]["n_sem_gt_syn_mid"]
    res["verdicts"] = {"H173.1": "HELD" if fin >= 5 else "BROKEN" if fin <= 2 else "NEITHER",
                       "H173.2": "HELD" if ini <= 2 and fin >= ini + 3 else "BROKEN" if ini >= 5 else "NEITHER",
                       "H173.3": "HELD" if rho >= 0.5 else "BROKEN" if rho <= 0 else "NEITHER"}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
