"""Spike 119 (pre-registered in SPIKE_119_REPORT.md): is the transformer's growing state loss (P241) about
composition depth or about training length? Depth-4 transformers (standard and NextLat) trained on length-60
sequences; error by position compared with Spike 117's length-30 NextLat models.

  python -m experiments.spike119 run PART/K | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike109 as S109
from experiments import spike114 as S114
from experiments import spike87 as S87

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike119_raw"
OUT = ROOT / "experiments" / "results" / "spike119.json"
R117 = ROOT / "experiments" / "results" / "spike117_raw"
STEPS, T, LAM = 6000, 60, 1.0


def train(A, seed, nextlat):
    import torch
    nn = torch.nn; Dl, O = S109.automaton(A); L = Dl.shape[0]
    torch.manual_seed(seed); rng = np.random.default_rng(seed)
    mdl = S114.build_tf(L, 4); params = list(mdl.parameters())
    if nextlat:
        dyn = nn.Sequential(nn.Linear(128, 128), nn.GELU(), nn.Linear(128, 64)); emb = nn.Embedding(L, 64)
        params += list(dyn.parameters()) + list(emb.parameters())
    opt = torch.optim.Adam(params, lr=0.003); sch = torch.optim.lr_scheduler.CosineAnnealingLR(opt, STEPS)
    bce = nn.functional.binary_cross_entropy_with_logits
    def sample(B, Tn, r):
        X = r.integers(0, L, size=(B, Tn)); Y = np.zeros((B, Tn, 1), np.float32)
        for b in range(B):
            _, o = S109.roll(Dl, O, A["s0"], X[b]); Y[b, :, 0] = o
        return X, Y
    for _ in range(STEPS):
        X, Y = sample(32, T, rng); Xt, Yt = torch.tensor(X), torch.tensor(Y); H = mdl.hidden(Xt); loss = bce(mdl.h(H), Yt)
        if nextlat:
            hh = dyn(torch.cat([H[:, :-1], emb(Xt[:, 1:])], -1))
            loss = loss + LAM * ((hh - H[:, 1:].detach()) ** 2).mean() + bce(mdl.h(hh), Yt[:, 1:])
        opt.zero_grad(); loss.backward(); opt.step(); sch.step()
    with torch.no_grad():
        X, Y = sample(400, T, np.random.default_rng(seed + 10 ** 6))
        err = ((mdl(torch.tensor(X)) > 0).float() != torch.tensor(Y)).float()[..., 0].numpy()
    return err.mean(0).tolist()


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
        seed = 10_900 + 10 * A["id"] + 3
        r = {"id": A["id"], "err_std": train(A, seed, False), "err_nextlat": train(A, seed, True)}
        pth.write_text(json.dumps(r)); print(A["id"], np.mean(r["err_std"]), np.mean(r["err_nextlat"]), flush=True)


def analyse():
    R = [json.loads(p.read_text()) for p in sorted(RAW.glob("*.json"))]
    B = {json.loads(p.read_text())["id"]: json.loads(p.read_text()) for p in sorted(R117.glob("*.json"))}
    win = lambda e, a, b: float(np.mean(e[a - 1:b]))
    e60 = np.mean([r["err_nextlat"] for r in R], 0); s60 = np.mean([r["err_std"] for r in R], 0)
    e30 = np.mean([B[r["id"]]["err_rate_by_position"] for r in R], 0)
    w30_30, w30_60 = win(e30, 25, 30), win(e60, 25, 30)
    late60 = win(e60, 50, 60); late_std = win(s60, 50, 60)
    res = {"n_automata": len(R), "nextlat_len30_err_25_30": w30_30, "nextlat_len60_err_25_30": w30_60,
           "nextlat_len60_err_50_60": late60, "std_len60_err_50_60": late_std,
           "err_curve_nextlat_len60": [round(x, 4) for x in e60.tolist()], "err_curve_std_len60": [round(x, 4) for x in s60.tolist()],
           "err_curve_nextlat_len30": [round(x, 4) for x in e30.tolist()]}
    r1 = w30_60 / max(w30_30, 1e-9); r2 = late60 / max(w30_60, 1e-9); r3 = 1 - late60 / max(late_std, 1e-9)
    res.update({"ratio_len60_vs_len30_at_25_30": r1, "growth_50_60_over_25_30": r2, "nextlat_relative_reduction_50_60": r3})
    res["verdicts"] = {"H119.1": "HELD" if r1 >= 0.8 else "BROKEN" if r1 <= 0.5 else "NEITHER",
                       "H119.2": "HELD" if r2 >= 1.5 else "BROKEN" if r2 <= 1.0 else "NEITHER",
                       "H119.3": "HELD" if r3 >= 0.2 else "BROKEN" if r3 <= 0 else "NEITHER"}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps({k: v for k, v in res.items() if not k.startswith("err_curve")}, indent=1))


if __name__ == "__main__":
    {"run": lambda: run(sys.argv[2] if len(sys.argv) > 2 else "0/1"), "analyse": analyse}[sys.argv[1]]()
