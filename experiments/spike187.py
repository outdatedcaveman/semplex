"""Spike 187 (pre-registered in SPIKE_187_REPORT.md): a soft Nerode-consistency regulariser at low data.

  python -m experiments.spike187 run K/N | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike109 as S109
from experiments import spike182 as S182
from experiments import spike87 as S87

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike187_raw"
OUT = ROOT / "experiments" / "results" / "spike187.json"
NS, SEEDS, STEPS, LAM, NB, KSUF, LSUF, EPS = (8, 32), (0, 1), 1500, 0.5, 48, 4, 6, 0.1
ARMS = ("plain", "nerode", "random")


def train(A, N, s, arm):
    import torch
    from experiments.spike60 import build
    Dl, O = S109.automaton(A); L = Dl.shape[0]; s0 = A["s0"]; seed = 18_200 + 10 * A["id"] + N + s
    torch.manual_seed(seed); rng = np.random.default_rng(seed)
    Xtr = rng.integers(0, L, (N, 30)); Ytr = torch.tensor(S182.labels(Dl, O, s0, Xtr))[..., None]
    mdl = build("gru", L, 1); opt = torch.optim.Adam(mdl.parameters(), lr=0.003); sch = torch.optim.lr_scheduler.CosineAnnealingLR(opt, STEPS)
    ur = np.random.default_rng(seed + 7)
    for _ in range(STEPS):
        loss = torch.nn.functional.binary_cross_entropy_with_logits(mdl(torch.tensor(Xtr)), Ytr)
        if arm != "plain":
            Xu = torch.tensor(ur.integers(0, L, (NB, 30))); t = int(ur.integers(5, 30))
            h = mdl.hidden(Xu[:, :t])[:, -1]  # (NB, 64)
            with torch.no_grad():
                Su = torch.tensor(ur.integers(0, L, (KSUF, LSUF)))
                beh = torch.stack([torch.sigmoid(mdl.h(mdl.hidden(Su[k].repeat(NB, 1), h[None]))[..., 0]) for k in range(KSUF)], 1).reshape(NB, -1)
                bd = (beh[:, None] - beh[None]).abs().amax(-1) + torch.eye(NB) * 9.0; iu = torch.triu_indices(NB, NB, 1); v = bd[iu[0], iu[1]]
                q = torch.quantile(v, 0.10); close = (bd <= q) & ~torch.eye(NB, dtype=torch.bool)
                if arm == "random":
                    perm = torch.randperm(NB * NB); flat = torch.zeros(NB * NB, dtype=torch.bool); flat[perm[:int(close.sum())]] = True
                    close = flat.reshape(NB, NB) & ~torch.eye(NB, dtype=torch.bool)
            d2 = ((h[:, None] - h[None]) ** 2).sum(-1)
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
    torch.set_num_threads(1); RAW.mkdir(parents=True, exist_ok=True); k0, K0 = map(int, part.split("/")); j = -1
    for A in json.load(open(S87.PRED))["automata"]:
        for N in NS:
            for s in SEEDS:
                j += 1; f = RAW / f"{A['id']}_{N}_{s}.json"
                if j % K0 != k0 or f.exists():
                    continue
                r = {"id": A["id"], "N": N, "seed": s}
                for arm in ARMS:
                    r[arm] = train(A, N, s, arm)
                f.write_text(json.dumps(r)); print(r, flush=True)


def analyse():
    R = [json.loads(p.read_text()) for p in sorted(RAW.glob("*.json"))]
    g = {T_: {c: [r["nerode"][f"acc{T_}"] - r[c][f"acc{T_}"] for r in R] for c in ("plain", "random")} for T_ in (30, 120)}
    m = {T_: {c: float(np.mean(v)) for c, v in d.items()} for T_, d in g.items()}
    share = float(np.mean([x > 0 for x in g[30]["plain"]]))
    h1 = "HELD" if m[30]["plain"] >= 0.02 and share >= 0.6 else ("BROKEN" if m[30]["plain"] <= 0 else "NEITHER")
    h2 = "HELD" if m[30]["random"] >= 0.01 else ("BROKEN" if m[30]["random"] <= 0 else "NEITHER")
    res = {"n_runs": len(R), "mean_gain": m, "share_nerode_gt_plain_30": share,
           "mean_acc": {arm: {T_: float(np.mean([r[arm][f"acc{T_}"] for r in R])) for T_ in (30, 120)} for arm in ARMS},
           "verdicts": {"H187.1": h1, "H187.2": h2}, "rows": R}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps({k: v for k, v in res.items() if k != "rows"}, indent=1))


if __name__ == "__main__":
    {"run": lambda: run(sys.argv[2] if len(sys.argv) > 2 else "0/1"), "analyse": analyse}[sys.argv[1]]()
