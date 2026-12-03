"""Spike 114 (pre-registered in SPIKE_114_REPORT.md): deeper transformers (4 layers), with and without NextLat, on the
16 Spike 87 automata: learning and transfer of the state into a GRU recipient (Spike 113's saved gru_a).

  python -m experiments.spike114 run PART/K | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike109 as S109
from experiments import spike111 as S111
from experiments import spike87 as S87

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike114_raw"
OUT = ROOT / "experiments" / "results" / "spike114.json"
REC = ROOT / "experiments" / "results" / "spike113_raw"
STEPS, DEPTH, LAM = 6000, 4, 1.0


def build_tf(L, depth):
    import torch
    nn = torch.nn
    class T(nn.Module):
        def __init__(s):
            super().__init__(); s.e = nn.Embedding(L, 64); s.p = nn.Embedding(64, 64)
            layer = nn.TransformerEncoderLayer(64, 4, 128, dropout=0.0, batch_first=True, norm_first=True)
            s.t = nn.TransformerEncoder(layer, depth, enable_nested_tensor=False); s.n = nn.LayerNorm(64); s.h = nn.Linear(64, 1)
        def hidden(s, X):
            Tn = X.shape[1]; mask = torch.triu(torch.full((Tn, Tn), float("-inf")), 1)
            return s.n(s.t(s.e(X) + s.p(torch.arange(Tn))[None], mask=mask, is_causal=True))
        def forward(s, X):
            return s.h(s.hidden(X))
    return T()


def train(A, seed, nextlat):
    import torch
    nn = torch.nn; Dl, O = S109.automaton(A); L = Dl.shape[0]
    torch.manual_seed(seed); rng = np.random.default_rng(seed)
    mdl = build_tf(L, DEPTH); params = list(mdl.parameters())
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
        X, Y = sample(64, 30, rng); Xt, Yt = torch.tensor(X), torch.tensor(Y); H = mdl.hidden(Xt)
        loss = bce(mdl.h(H), Yt)
        if nextlat:
            hh = dyn(torch.cat([H[:, :-1], emb(Xt[:, 1:])], -1))
            loss = loss + LAM * ((hh - H[:, 1:].detach()) ** 2).mean() + bce(mdl.h(hh), Yt[:, 1:])
        opt.zero_grad(); loss.backward(); opt.step(); sch.step()
    with torch.no_grad():
        X, Y = sample(500, 30, np.random.default_rng(seed + 10 ** 6))
        fit = float(((mdl(torch.tensor(X)) > 0).float() == torch.tensor(Y)).float().mean())
    return mdl, fit


def run(part="0/1"):
    import torch
    from experiments.spike60 import build
    torch.set_num_threads(1); RAW.mkdir(parents=True, exist_ok=True)
    P = json.load(open(S87.PRED)); k, K = map(int, part.split("/"))
    for j, A in enumerate(P["automata"]):
        if j % K != k:
            continue
        pth = RAW / f"{A['id']}.json"
        if pth.exists():
            continue
        Dl, _ = S109.automaton(A)
        rec = build("gru", Dl.shape[0], 1); rec.load_state_dict(torch.load(REC / f"{A['id']}_gru_a.pt")); rec.eval()
        base = 10_900 + 10 * A["id"] + 3; r = {"id": A["id"], "fit": {}}
        for name, nl in (("tf4", False), ("tf4_nextlat", True)):
            mdl, f = train(A, base, nl); r["fit"][name] = f
            r[name] = S111.transfer(A, rec, mdl, np.random.default_rng(11_400 + A["id"]))
        pth.write_text(json.dumps(r)); print(json.dumps(r), flush=True)


def analyse():
    from scipy.stats import spearmanr
    R = [json.loads(p.read_text()) for p in sorted(RAW.glob("*.json"))]
    nfit = {k: sum(r["fit"][k] >= 0.99 for r in R) for k in ("tf4", "tf4_nextlat")}
    pool = lambda k: sum(r[k]["rot"] * r[k]["n_info"] for r in R) / sum(r[k]["n_info"] for r in R)
    res = {"n_automata": len(R), "n_fit_099": nfit, "n_fit_099_depth2_spike111": {"tf": 3, "nextlat": 3},
           "mean_fit": {k: float(np.mean([r["fit"][k] for r in R])) for k in ("tf4", "tf4_nextlat")},
           "transfer": {k: pool(k) for k in ("tf4", "tf4_nextlat")},
           "rho_fit_transfer": {k: float(spearmanr([r["fit"][k] for r in R], [r[k]["rot"] for r in R])[0]) for k in ("tf4", "tf4_nextlat")}}
    v1 = "HELD" if nfit["tf4"] >= 8 else "BROKEN" if nfit["tf4"] <= 3 else "NEITHER"
    d2 = nfit["tf4_nextlat"] - nfit["tf4"]; v2 = "HELD" if d2 >= 2 else "BROKEN" if d2 <= 0 else "NEITHER"
    d3 = res["transfer"]["tf4_nextlat"] - res["transfer"]["tf4"]; v3 = "HELD" if d3 >= 0.05 else "BROKEN" if d3 <= 0 else "NEITHER"
    res["verdicts"] = {"H114.1": v1, "H114.2": v2, "H114.3": v3}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": lambda: run(sys.argv[2] if len(sys.argv) > 2 else "0/1"), "analyse": analyse}[sys.argv[1]]()
