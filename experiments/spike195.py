"""Spike 195 (pre-registered in SPIKE_195_REPORT.md): label-free model selection by the size of the extracted machine.

  python -m experiments.spike195 run K/N | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike109 as S109
from experiments import spike180 as S180
from experiments import spike182 as S182
from experiments import spike87 as S87

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike195_raw"
OUT = ROOT / "experiments" / "results" / "spike195.json"
N_LAB, CANDS, K = 16, [(steps, s) for steps in (300, 1500, 4000) for s in (0, 1)], 48


def candidate(A, Xtr, Ytr, steps, s):
    import torch
    from sklearn.cluster import KMeans
    from experiments.spike60 import build
    Dl, O = S109.automaton(A); L = Dl.shape[0]; s0 = A["s0"]; seed = 19_500 + 10 * A["id"] + s
    torch.manual_seed(seed); mdl = build("gru", L, 1); opt = torch.optim.Adam(mdl.parameters(), lr=0.003); sch = torch.optim.lr_scheduler.CosineAnnealingLR(opt, steps)
    Yt = torch.tensor(Ytr)[..., None]
    for _ in range(steps):
        loss = torch.nn.functional.binary_cross_entropy_with_logits(mdl(torch.tensor(Xtr)), Yt); opt.zero_grad(); loss.backward(); opt.step(); sch.step()
    mdl.eval(); X = np.random.default_rng(seed + 1).integers(0, L, (S180.N_SEQ, S180.T))
    with torch.no_grad():
        tl = float(torch.nn.functional.binary_cross_entropy_with_logits(mdl(torch.tensor(Xtr)), Yt))
        Hh = mdl.hidden(torch.tensor(X)); H = np.vstack([np.zeros((1, Hh.shape[-1])), Hh.reshape(-1, Hh.shape[-1]).numpy()]).astype(np.float32)
        yhat = (mdl.h(torch.tensor(H))[:, 0].numpy() > 0).astype(float)
        Fx = [mdl.hidden(torch.full((len(H), 1), x, dtype=torch.long), torch.tensor(H)[None])[:, 0].numpy().astype(np.float32) for x in range(L)]
        km = KMeans(K, n_init=4, random_state=seed).fit(H); size = S180.moore_min(*S180.machine(km.labels_, [km.predict(F) for F in Fx], yhat, K, L, int(km.labels_[0])))
        Xs = np.random.default_rng(19_599 + A["id"]).integers(0, L, (300, 30)); Y = S182.labels(Dl, O, s0, Xs)
        acc = float(np.mean((mdl(torch.tensor(Xs))[..., 0].numpy() > 0) == Y))
    return {"steps": steps, "seed": s, "train_loss": tl, "size": size, "acc": acc}


def run(part="0/1"):
    import torch
    torch.set_num_threads(1); RAW.mkdir(parents=True, exist_ok=True); k0, K0 = map(int, part.split("/"))
    for j, A in enumerate(json.load(open(S87.PRED))["automata"]):
        f = RAW / f"{A['id']}.json"
        if j % K0 != k0 or f.exists():
            continue
        Dl, O = S109.automaton(A); rng = np.random.default_rng(19_500 + A["id"]); Xtr = rng.integers(0, Dl.shape[0], (N_LAB, 30)); Ytr = S182.labels(Dl, O, A["s0"], Xtr)
        C = [candidate(A, Xtr, Ytr, st, s) for st, s in CANDS]; f.write_text(json.dumps({"id": A["id"], "cands": C})); print(A["id"], C, flush=True)


def analyse():
    R = [json.loads(p.read_text()) for p in sorted(RAW.glob("*.json"))]; sel, rnd, tl = [], [], []
    for r in R:
        C = r["cands"]; accs = np.array([c["acc"] for c in C]); sz = np.array([c["size"] for c in C]); lo = np.array([c["train_loss"] for c in C])
        sel.append(accs[sz == sz.min()].mean()); rnd.append(accs.mean()); tl.append(accs[lo == lo.min()].mean())
    g_r = float(np.mean(np.array(sel) - np.array(rnd))); g_t = float(np.mean(np.array(sel) - np.array(tl)))
    v = {"H195.1": "HELD" if g_r >= 0.02 else "BROKEN" if g_r <= 0 else "NEITHER", "H195.2": "HELD" if g_t >= 0.01 else "BROKEN" if g_t <= 0 else "NEITHER"}
    res = {"n": len(R), "acc_selected": float(np.mean(sel)), "acc_random": float(np.mean(rnd)), "acc_min_train_loss": float(np.mean(tl)),
           "gain_vs_random": g_r, "gain_vs_train_loss": g_t, "verdicts": v, "rows": R}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps({k: x for k, x in res.items() if k != "rows"}, indent=1))


if __name__ == "__main__":
    {"run": lambda: run(sys.argv[2] if len(sys.argv) > 2 else "0/1"), "analyse": analyse}[sys.argv[1]]()
