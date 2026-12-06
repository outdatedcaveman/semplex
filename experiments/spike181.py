"""Spike 181 (pre-registered in SPIKE_181_REPORT.md): length repair by extraction, and K-stability as a label-free certificate.

  python -m experiments.spike181 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys
from collections import deque

import numpy as np

from experiments import spike109 as S109
from experiments import spike113 as S113
from experiments import spike180 as S180
from experiments import spike87 as S87

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike181_raw"
OUT = ROOT / "experiments" / "results" / "spike181.json"
KS, LENS, NSTR = (32, 48, 64), (30, 120, 480), 300


def mach_equiv(m1, m2, L):
    (d1, o1, c1), (d2, o2, c2) = m1, m2; seen = {(c1, c2)}; dq = deque([(c1, c2)])
    while dq:
        a, b = dq.popleft()
        for x in range(L):
            a2, b2 = d1[a][x], d2[b][x]
            if o1[a2] != o2[b2]:
                return False
            if (a2, b2) not in seen:
                seen.add((a2, b2)); dq.append((a2, b2))
    return True


def run():
    import torch
    from sklearn.cluster import KMeans
    from experiments.spike60 import build
    torch.set_num_threads(2); RAW.mkdir(parents=True, exist_ok=True); rows = []
    for A in json.load(open(S87.PRED))["automata"]:
        Dl, O = S109.automaton(A); L = Dl.shape[0]; s0 = A["s0"]
        for tag in ("gru_a", "gru_b"):
            mdl = build("gru", L, 1); mdl.load_state_dict(torch.load(S113.RAW / f"{A['id']}_{tag}.pt")); mdl.eval()
            rng = np.random.default_rng(18_000 + A["id"]); X = rng.integers(0, L, (S180.N_SEQ, S180.T))
            with torch.no_grad():
                Hh = mdl.hidden(torch.tensor(X))
                H = np.vstack([np.zeros((1, Hh.shape[-1])), Hh.reshape(-1, Hh.shape[-1]).numpy()]).astype(np.float32)
                yhat = (mdl.h(torch.tensor(H))[:, 0].numpy() > 0).astype(float)
                Fx = [mdl.hidden(torch.full((len(H), 1), x, dtype=torch.long), torch.tensor(H)[None])[:, 0].numpy().astype(np.float32) for x in range(L)]
            M = {}
            for K in KS:
                km = KMeans(K, n_init=4, random_state=18_000 + A["id"]).fit(H)
                M[K] = S180.machine(km.labels_, [km.predict(F) for F in Fx], yhat, K, L, int(km.labels_[0]))
            r = {"id": A["id"], "model": tag, "exact48": S180.equivalent(Dl, O, s0, *M[48]),
                 "stable": all(mach_equiv(M[a], M[b], L) for a, b in ((32, 48), (48, 64), (32, 64)))}
            d, o, c0 = M[48]
            for T_ in LENS:
                rs = np.random.default_rng(18_100 + A["id"] + T_); Xs = rs.integers(0, L, (NSTR, T_)); Q = np.zeros((NSTR, T_), int); Mo = np.zeros((NSTR, T_), int)
                for b in range(NSTR):
                    q, c = s0, c0
                    for t in range(T_):
                        q, c = Dl[Xs[b, t]][q], d[c][Xs[b, t]]; Q[b, t] = q; Mo[b, t] = o[c]
                with torch.no_grad():
                    net = (mdl(torch.tensor(Xs))[..., 0].numpy() > 0).astype(int)
                r[f"net{T_}"] = float(np.mean(net == O[Q])); r[f"mach{T_}"] = float(np.mean(Mo == O[Q]))
            rows.append(r); print(r, flush=True)
    (RAW / "rows.json").write_text(json.dumps(rows))


def analyse():
    R = json.loads((RAW / "rows.json").read_text()); n = len(R)
    ge = sum(r["mach480"] >= r["net480"] for r in R); gap = float(np.mean([r["mach480"] - r["net480"] for r in R]))
    robust = sum(r["net480"] >= 0.99 for r in R)
    agree = sum(r["stable"] == r["exact48"] for r in R); st = [r for r in R if r["stable"]]
    prec = float(np.mean([r["exact48"] for r in st])) if st else None
    h1 = "NO VERDICT" if robust >= 28 else ("HELD" if ge >= 28 and gap >= 0.02 else ("BROKEN" if gap <= 0 else "NEITHER"))
    h2 = "HELD" if agree >= 28 and prec is not None and prec >= 0.95 else ("BROKEN" if agree <= 20 else "NEITHER")
    res = {"n": n, "mach_ge_net_480": ge, "mean_gap_480": gap, "net_robust_480": robust,
           "mean_acc": {f"{w}{T_}": float(np.mean([r[f"{w}{T_}"] for r in R])) for w in ("net", "mach") for T_ in LENS},
           "n_stable": len(st), "n_exact48": sum(r["exact48"] for r in R), "agree": agree, "precision_stable": prec,
           "verdicts": {"H181.1": h1, "H181.2": h2}, "rows": R}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps({k: v for k, v in res.items() if k != "rows"}, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
