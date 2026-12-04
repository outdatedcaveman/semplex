"""Spike 111 (pre-registered in SPIKE_111_REPORT.md): NextLat transformers (Teoh et al., arXiv:2511.05963) on the
16 Spike 87 automata. Does a next-latent objective lift fit and make the transformer's state transportable into a GRU?

  python -m experiments.spike111 run PART/K | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike109 as S109
from experiments import spike87 as S87

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike111_raw"
OUT = ROOT / "experiments" / "results" / "spike111.json"
STEPS, LAM = 6000, 1.0


def train_nextlat(A, seed):
    import torch
    from experiments.spike60 import build
    nn = torch.nn; Dl, O = S109.automaton(A); L = Dl.shape[0]
    torch.manual_seed(seed); rng = np.random.default_rng(seed)
    mdl = build("tf", L, 1)
    dyn = nn.Sequential(nn.Linear(64 + 64, 128), nn.GELU(), nn.Linear(128, 64))
    emb = nn.Embedding(L, 64)
    params = list(mdl.parameters()) + list(dyn.parameters()) + list(emb.parameters())
    opt = torch.optim.Adam(params, lr=0.003); sch = torch.optim.lr_scheduler.CosineAnnealingLR(opt, STEPS)
    def sample(B, T, r):
        X = r.integers(0, L, size=(B, T)); Y = np.zeros((B, T, 1), np.float32)
        for b in range(B):
            _, o = S109.roll(Dl, O, A["s0"], X[b]); Y[b, :, 0] = o
        return X, Y
    bce = nn.functional.binary_cross_entropy_with_logits
    for _ in range(STEPS):
        X, Y = sample(64, 30, rng); Xt, Yt = torch.tensor(X), torch.tensor(Y)
        H = mdl.hidden(Xt)
        hhat = dyn(torch.cat([H[:, :-1], emb(Xt[:, 1:])], -1))
        loss = bce(mdl.h(H), Yt) + LAM * ((hhat - H[:, 1:].detach()) ** 2).mean() + bce(mdl.h(hhat), Yt[:, 1:])
        opt.zero_grad(); loss.backward(); opt.step(); sch.step()
    with torch.no_grad():
        X, Y = sample(500, 30, np.random.default_rng(seed + 10 ** 6))
        fit = float(((mdl(torch.tensor(X)) > 0).float() == torch.tensor(Y)).float().mean())
    return mdl, fit


def transfer(A, rec, don, rng):
    Dl, O = S109.automaton(A); L, m = Dl.shape
    Xf = rng.integers(0, L, size=(S109.N_FIT, S109.PRE)); Xt = rng.integers(0, L, size=(S109.N_TEST, S109.PRE)); U = rng.integers(0, L, size=(S109.N_TEST, S109.SUF))
    qs = np.array([S109.roll(Dl, O, A["s0"], x)[0] for x in Xt])
    target = np.array([S109.roll(Dl, O, q, u)[1] for q, u in zip(qs, U)], bool)
    allst = np.array([[S109.roll(Dl, O, s, u)[1] for s in range(m)] for u in U], bool)
    info = ~(allst.all(1) | (~allst).all(1))
    f = S109.procrustes(S109.keys(don, Xf), S109.keys(rec, Xf))
    Q, _ = np.linalg.qr(rng.standard_normal((64, 64))); Kd = S109.keys(don, Xf); Kr = S109.keys(rec, Xf)
    s = np.linalg.norm(Kr - Kr.mean(0)) / np.linalg.norm(Kd - Kd.mean(0)); frand = lambda X: (X - Kd.mean(0)) @ Q * s + Kr.mean(0)
    acc = lambda fn: float((S109.run_suffix(rec, fn(S109.keys(don, Xt)), U) == target)[info].mean())
    return {"rot": acc(f), "random": acc(frand), "n_info": int(info.sum())}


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
        base = 10_900 + 10 * A["id"]
        rec, frec = S109.train(A, "gru", "lin", base + 0)
        tf, ftf = S109.train(A, "tf", "lin", base + 3)          # identical to Spike 109's transformer
        nl, fnl = train_nextlat(A, base + 3)
        r = {"id": A["id"], "fit": {"gru": frec, "tf": ftf, "nextlat": fnl},
             "tf": transfer(A, rec, tf, np.random.default_rng(11_100 + A["id"])),
             "nextlat": transfer(A, rec, nl, np.random.default_rng(11_100 + A["id"]))}
        pth.write_text(json.dumps(r)); print(json.dumps(r), flush=True)


def analyse():
    from scipy.stats import spearmanr
    R = [json.loads(p.read_text()) for p in sorted(RAW.glob("*.json"))]
    nfit = {k: sum(r["fit"][k] >= 0.99 for r in R) for k in ("tf", "nextlat")}
    pool = lambda k, f: sum(r[k][f] * r[k]["n_info"] for r in R) / sum(r[k]["n_info"] for r in R)
    res = {"n_automata": len(R), "n_fit_099": nfit, "mean_fit": {k: float(np.mean([r["fit"][k] for r in R])) for k in ("gru", "tf", "nextlat")},
           "transfer": {k: {"rot": pool(k, "rot"), "random": pool(k, "random")} for k in ("tf", "nextlat")},
           "rho_fit_transfer_nextlat": float(spearmanr([r["fit"]["nextlat"] for r in R], [r["nextlat"]["rot"] for r in R])[0])}
    d_fit = nfit["nextlat"] - nfit["tf"]; d_tr = res["transfer"]["nextlat"]["rot"] - res["transfer"]["tf"]["rot"]
    rho = res["rho_fit_transfer_nextlat"]
    res["verdicts"] = {"H111.1": "HELD" if d_fit >= 4 else "BROKEN" if d_fit <= 0 else "NEITHER",
                       "H111.2": "HELD" if d_tr >= 0.05 else "BROKEN" if d_tr <= 0 else "NEITHER",
                       "H111.3": "HELD" if rho >= 0.5 else "BROKEN" if rho <= 0.1 else "NEITHER"}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": lambda: run(sys.argv[2] if len(sys.argv) > 2 else "0/1"), "analyse": analyse}[sys.argv[1]]()
