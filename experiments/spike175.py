"""Spike 175 (pre-registered in SPIKE_175_REPORT.md): Olmicro 275M and 810M, all layers, low-recency automata.

  python -m experiments.spike175 run | analyse
"""
from __future__ import annotations

import json
import os
import pathlib
import sys

import numpy as np
from scipy.stats import spearmanr

from experiments import spike173 as S173
from experiments import spike87 as S87

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike175_raw"
OUT = ROOT / "experiments" / "results" / "spike175.json"
MODELS = ("allenai/olmicro-275m-base", "allenai/olmicro-810m-base")
IDS = (256, 205, 194, 359, 223, 344)


def run():
    import torch
    from transformers import AutoModelForCausalLM
    torch.set_num_threads(4); RAW.mkdir(parents=True, exist_ok=True)
    autos = {A["id"]: A for A in json.load(open(S87.PRED))["automata"] if A["id"] in IDS}
    for repo in MODELS:
        tag = repo.split("-")[1]
        if all((RAW / f"{tag}_{i}.json").exists() for i in IDS):
            continue
        m = AutoModelForCausalLM.from_pretrained(repo, trust_remote_code=True, dtype=torch.float32); m.eval()
        for i in IDS:
            f = RAW / f"{tag}_{i}.json"
            if f.exists():
                continue
            X, Q, toks, Dl, O = S173.prompts(autos[i])
            with torch.no_grad():
                out = m(torch.tensor(toks), output_hidden_states=True)
            pos = [2 * t for t in range(S173.START, S173.STEPS)]
            lg = out.logits[:, pos, :][:, :, list(S173.OUTT)].numpy()
            acc = float(np.mean((lg[:, :, 1] > lg[:, :, 0]) == O[Q[:, S173.START:]].astype(bool)))
            Qf = Q[:, S173.START:].ravel(); last = np.stack([X[:, S173.START - j:S173.STEPS - j] for j in range(3)], -1).reshape(-1, 3)
            layers = []
            for li in range(1, len(out.hidden_states)):
                Hf = out.hidden_states[li][:, pos, :].reshape(-1, out.hidden_states[li].shape[-1]).numpy()
                layers.append(S173.geometry(Hf, Qf, last, Dl, O, np.random.default_rng(17_350 + i)))
            r = {"model": tag, "id": i, "icl_acc": acc, "layers": layers}
            f.write_text(json.dumps(r)); print(tag, i, round(acc, 3), [(round(l["rho_sem"] or 0, 2), round(l["rho_syn"], 2)) for l in layers], flush=True)
        del m
        hub = pathlib.Path(os.environ.get("HF_HOME", pathlib.Path.home() / ".cache" / "huggingface")) / "hub"
        for b in hub.rglob("*"):
            if b.is_file() and b.stat().st_size > 50_000_000:
                b.unlink()


def analyse():
    R = {(r["model"], r["id"]): r for r in (json.loads(p.read_text()) for p in RAW.glob("*.json"))}
    def margin(r):
        return max((l["rho_sem"] or -1) - l["rho_syn"] for l in r["layers"])
    cells = {k: {"M": margin(r), "n_sem_layers": sum(1 for l in r["layers"] if l["rho_sem"] is not None and l["rho_sem"] > l["rho_syn"]),
                 "best_layer": int(np.argmax([(l["rho_sem"] or -1) - l["rho_syn"] for l in r["layers"]])) + 1, "icl_acc": r["icl_acc"]} for k, r in R.items()}
    big = [cells[("810m", i)] for i in IDS if ("810m", i) in cells]; small = {i: cells[("275m", i)] for i in IDS if ("275m", i) in cells}
    wins = sum(1 for i in IDS if ("810m", i) in cells and i in small and cells[("810m", i)]["M"] > small[i]["M"])
    rho = float(spearmanr([c["M"] for c in cells.values()], [c["icl_acc"] for c in cells.values()])[0])
    n_pos = sum(1 for c in big if c["M"] > 0)
    res = {"cells": {f"{k[0]}_{k[1]}": v for k, v in cells.items()}, "n810_M_pos": n_pos, "wins_810_over_275": wins, "rho_M_icl": rho}
    res["verdicts"] = {"H175.1": "HELD" if n_pos >= 3 else "BROKEN" if n_pos == 0 else "NEITHER",
                       "H175.2": "HELD" if wins >= 4 else "BROKEN" if wins <= 2 else "NEITHER",
                       "H175.3": "HELD" if rho >= 0.5 else "BROKEN" if rho <= 0 else "NEITHER"}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
