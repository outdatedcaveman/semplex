"""Spike 167 (pre-registered in SPIKE_167_REPORT.md): semantic (Nerode) vs syntactic (recency) geometry of GRU states.

  python -m experiments.spike167 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys
from collections import deque

import numpy as np
from scipy.stats import spearmanr

from experiments import spike109 as S109
from experiments import spike113 as S113
from experiments import spike87 as S87

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike167_raw"
OUT = ROOT / "experiments" / "results" / "spike167.json"
N_SEQ, T, BURN, NPAIR = 300, 30, 5, 5000


def nerode(Dl, O):
    m = Dl.shape[1]; k = np.full((m, m), np.inf)
    for a in range(m):
        for b in range(m):
            if O[a] != O[b]:
                k[a, b] = 0
                continue
            seen = {(a, b)}; dq = deque([((a, b), 0)])
            while dq:
                (p, q), d = dq.popleft()
                for x in range(Dl.shape[0]):
                    p2, q2 = Dl[x][p], Dl[x][q]
                    if O[p2] != O[q2]:
                        k[a, b] = d + 1; dq.clear(); break
                    if (p2, q2) not in seen:
                        seen.add((p2, q2)); dq.append(((p2, q2), d + 1))
    return k


def run():
    import torch
    from experiments.spike60 import build
    torch.set_num_threads(2); RAW.mkdir(parents=True, exist_ok=True)
    P = json.load(open(S87.PRED)); rows = []
    for A in P["automata"]:
        Dl, O = S109.automaton(A); L = Dl.shape[0]
        mdl = build("gru", L, 1); mdl.load_state_dict(torch.load(S113.RAW / f"{A['id']}_gru_a.pt")); mdl.eval()
        rng = np.random.default_rng(16_700 + A["id"]); X = rng.integers(0, L, size=(N_SEQ, T)); Q = np.zeros((N_SEQ, T), int)
        for b in range(N_SEQ):
            q = A["s0"]
            for t in range(T):
                q = Dl[X[b, t]][q]; Q[b, t] = q
        with torch.no_grad():
            H = mdl.hidden(torch.tensor(X)).numpy()
        k = nerode(Dl, np.array(O)); dsem = np.where(np.isinf(k), 0.0, 2.0 ** (-k))
        pos = [(b, t) for b in range(N_SEQ) for t in range(BURN, T)]
        Hf = np.array([H[b, t] for b, t in pos]); Qf = np.array([Q[b, t] for b, t in pos])
        last = np.array([[X[b, t - j] for j in range(3)] for b, t in pos])
        states = np.unique(Qf); r = {"id": A["id"], "n_states_visited": int(len(states))}
        if len(states) >= 4:
            mu = {q: Hf[Qf == q].mean(0) for q in states}
            pairs = [(a, b) for i, a in enumerate(states) for b in states[i + 1:]]
            cd = [np.linalg.norm(mu[a] - mu[b]) for a, b in pairs]; sd = [dsem[a, b] for a, b in pairs]
            r["rho_centroid"] = float(spearmanr(cd, sd)[0]) if np.std(sd) > 0 else None
        I = rng.integers(0, len(pos), NPAIR); J = rng.integers(0, len(pos), NPAIR)
        hd = np.linalg.norm(Hf[I] - Hf[J], axis=1); sd = dsem[Qf[I], Qf[J]]; mis = (last[I] != last[J]).sum(1)
        r["rho_sem"] = float(spearmanr(hd, sd)[0]) if np.std(sd) > 0 else None
        r["rho_syn"] = float(spearmanr(hd, mis)[0])
        same = Qf[I] == Qf[J]
        r["rho_within"] = float(spearmanr(hd[same], mis[same])[0]) if same.sum() > 50 and np.std(mis[same]) > 0 else None
        rows.append(r); print(r, flush=True)
    (RAW / "rows.json").write_text(json.dumps(rows))


def analyse():
    R = json.loads((RAW / "rows.json").read_text())
    rc = [r["rho_centroid"] for r in R if r.get("rho_centroid") is not None]
    ss = [(r["rho_sem"], r["rho_syn"]) for r in R if r["rho_sem"] is not None]
    rw = [r["rho_within"] for r in R if r["rho_within"] is not None]
    res = {"n_automata": len(R), "n_centroid": len(rc), "share_centroid_ge_05": float(np.mean([x >= 0.5 for x in rc])) if rc else None,
           "median_rho_centroid": float(np.median(rc)) if rc else None, "n_sem_gt_syn": int(sum(a > b for a, b in ss)), "n_sem_syn": len(ss),
           "median_rho_sem": float(np.median([a for a, _ in ss])), "median_rho_syn": float(np.median([b for _, b in ss])),
           "median_rho_within": float(np.median(rw)) if rw else None, "rows": R}
    v = {"H167.1": "NO VERDICT" if not rc else "HELD" if res["share_centroid_ge_05"] >= 0.6 else "BROKEN" if res["median_rho_centroid"] <= 0.2 else "NEITHER",
         "H167.2": "HELD" if res["n_sem_gt_syn"] >= 12 else "BROKEN" if res["n_sem_gt_syn"] <= 8 else "NEITHER",
         "H167.3": "HELD" if res["median_rho_within"] >= 0.3 else "BROKEN" if res["median_rho_within"] <= 0.1 else "NEITHER"}
    res["verdicts"] = v
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps({k: x for k, x in res.items() if k != "rows"}, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
