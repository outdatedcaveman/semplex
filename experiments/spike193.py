"""Spike 193 (pre-registered in SPIKE_193_REPORT.md): teacher-derived Nerode merging vs output distillation at low data.

  python -m experiments.spike193 run K/N | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike109 as S109
from experiments import spike113 as S113
from experiments import spike182 as S182
from experiments import spike87 as S87

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike193_raw"
OUT = ROOT / "experiments" / "results" / "spike193.json"
NS, STEPS, LAM, LKD, NB, KSUF, LSUF = (8, 32), 1500, 0.5, 1.0, 48, 8, 6
ARMS = ("kd", "kd_nerode", "kd_random")


def train(A, N, arm, teacher):
    import torch
    from experiments.spike60 import build
    Dl, O = S109.automaton(A); L = Dl.shape[0]; s0 = A["s0"]; seed = 18_200 + 10 * A["id"] + N
    torch.manual_seed(seed); rng = np.random.default_rng(seed)
    Xtr = rng.integers(0, L, (N, 30)); Ytr = torch.tensor(S182.labels(Dl, O, s0, Xtr))[..., None]
    mdl = build("gru", L, 1); opt = torch.optim.Adam(mdl.parameters(), lr=0.003); sch = torch.optim.lr_scheduler.CosineAnnealingLR(opt, STEPS)
    ur = np.random.default_rng(seed + 7)
    for _ in range(STEPS):
        loss = torch.nn.functional.binary_cross_entropy_with_logits(mdl(torch.tensor(Xtr)), Ytr)
        Xu = torch.tensor(ur.integers(0, L, (NB, 30))); t = int(ur.integers(5, 30))
        with torch.no_grad():
            tp = torch.sigmoid(teacher(Xu)); ht = teacher.hidden(Xu[:, :t])[:, -1]
            Su = torch.tensor(ur.integers(0, L, (KSUF, LSUF)))
            beh = torch.stack([teacher.h(teacher.hidden(Su[k].repeat(NB, 1), ht[None]))[..., 0] > 0 for k in range(KSUF)], 1).reshape(NB, -1)
            close = (beh[:, None] == beh[None]).all(-1) & ~torch.eye(NB, dtype=torch.bool)
        loss = loss + LKD * torch.nn.functional.binary_cross_entropy_with_logits(mdl(Xu), tp)
        if arm != "kd":
            if arm == "kd_random":
                with torch.no_grad():
                    k = int(close.sum()); flat = torch.zeros(NB * NB, dtype=torch.bool); flat[torch.randperm(NB * NB)[:k]] = True
                    close = flat.reshape(NB, NB) & ~torch.eye(NB, dtype=torch.bool)
            h = mdl.hidden(Xu[:, :t])[:, -1]; d2 = ((h[:, None] - h[None]) ** 2).sum(-1)
            if close.any():
                loss = loss + LAM * d2[close].mean() / (d2.mean().detach() + 1e-8)
        opt.zero_grad(); loss.backward(); opt.step(); sch.step()
    mdl.eval(); out = {}
    for T_ in (30, 120):
        Xs = np.random.default_rng(seed + 2 + T_).integers(0, L, (300, T_)); Y = S182.labels(Dl, O, s0, Xs)
        with torch.no_grad():
            out[f"acc{T_}"] = float(np.mean((mdl(torch.tensor(Xs))[..., 0].numpy() > 0) == Y))
    return out


def run(part="0/1"):
    import torch
    from experiments.spike60 import build
    torch.set_num_threads(1); RAW.mkdir(parents=True, exist_ok=True); k0, K0 = map(int, part.split("/")); j = -1
    for A in json.load(open(S87.PRED))["automata"]:
        Dl, _ = S109.automaton(A); teacher = build("gru", Dl.shape[0], 1); teacher.load_state_dict(torch.load(S113.RAW / f"{A['id']}_gru_a.pt")); teacher.eval()
        for p in teacher.parameters():
            p.requires_grad_(False)
        for N in NS:
            j += 1; f = RAW / f"{A['id']}_{N}.json"
            if j % K0 != k0 or f.exists():
                continue
            r = {"id": A["id"], "N": N}
            for arm in ARMS:
                r[arm] = train(A, N, arm, teacher)
            f.write_text(json.dumps(r)); print(r, flush=True)


def analyse():
    R = [json.loads(p.read_text()) for p in sorted(RAW.glob("*.json"))]
    g = {c: [r["kd_nerode"]["acc30"] - r[c]["acc30"] for r in R] for c in ("kd", "kd_random")}
    m = {c: float(np.mean(v)) for c, v in g.items()}
    v = {"H193.1": "HELD" if m["kd"] >= 0.01 else "BROKEN" if m["kd"] <= 0 else "NEITHER",
         "H193.2": "HELD" if m["kd_random"] >= 0.01 else "BROKEN" if m["kd_random"] <= 0 else "NEITHER"}
    res = {"n": len(R), "mean_gain30": m, "share_gt_kd": float(np.mean([x > 0 for x in g["kd"]])),
           "mean_acc": {a: {T_: float(np.mean([r[a][f"acc{T_}"] for r in R])) for T_ in (30, 120)} for a in ARMS}, "verdicts": v, "rows": R}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps({k: x for k, x in res.items() if k != "rows"}, indent=1))


if __name__ == "__main__":
    {"run": lambda: run(sys.argv[2] if len(sys.argv) > 2 else "0/1"), "analyse": analyse}[sys.argv[1]]()
