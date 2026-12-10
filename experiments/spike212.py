"""Spike 212 (pre-registered in SPIKE_212_REPORT.md): mean-width certificate for extraction; geometric price of distinctions.

  python -m experiments.spike212 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys
from collections import deque

import numpy as np

from experiments import spike109 as S109
from experiments import spike113 as S113
from experiments import spike167 as S167
from experiments import spike180 as S180
from experiments import spike87 as S87

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike212_raw"
OUT = ROOT / "experiments" / "results" / "spike212.json"


def moore_partition(delta, out, c0, L):
    R = {c0}; dq = deque([c0])
    while dq:
        c = dq.popleft()
        for d in delta[c]:
            if d not in R:
                R.add(d); dq.append(d)
    R = sorted(R); part = {c: out[c] for c in R}
    while True:
        sig = {c: (part[c],) + tuple(part[delta[c][x]] for x in range(L)) for c in R}
        ids = {}; new = {c: ids.setdefault(sig[c], len(ids)) for c in R}
        if len(set(new.values())) == len(set(part.values())):
            return new
        part = new


def mean_width(P, G):
    C = P - P.mean(0)
    return float(np.sqrt(2 * np.pi) * (C @ G.T).max(0).mean())


def run():
    import torch
    from sklearn.cluster import KMeans
    from experiments.spike60 import build
    torch.set_num_threads(2); RAW.mkdir(parents=True, exist_ok=True)
    exact = {(r["id"], r["model"]): r["R_exact"] for r in json.loads((S180.RAW / "rows.json").read_text())}
    stable = {(r["id"], r["model"]): r["stable"] for r in json.loads((ROOT / "experiments" / "results" / "spike181.json").read_text())["rows"]}
    rows = []
    for A in json.load(open(S87.PRED))["automata"]:
        Dl, O = S109.automaton(A); L = Dl.shape[0]; s0 = A["s0"]; st = S180.reachable(Dl, s0); cls, k = S180.classes(Dl, O, st)
        for tag in ("gru_a", "gru_b"):
            mdl = build("gru", L, 1); mdl.load_state_dict(torch.load(S113.RAW / f"{A['id']}_{tag}.pt")); mdl.eval()
            rng = np.random.default_rng(18_000 + A["id"]); X = rng.integers(0, L, (S180.N_SEQ, S180.T))
            with torch.no_grad():
                Hh = mdl.hidden(torch.tensor(X))
                H = np.vstack([np.zeros((1, Hh.shape[-1])), Hh.reshape(-1, Hh.shape[-1]).numpy()]).astype(np.float32)
                yhat = (mdl.h(torch.tensor(H, dtype=torch.float32))[:, 0].numpy() > 0).astype(float)
                Fx = [mdl.hidden(torch.full((len(H), 1), x, dtype=torch.long), torch.tensor(H, dtype=torch.float32)[None])[:, 0].numpy().astype(np.float32) for x in range(L)]
            km = KMeans(S180.K_FINE, n_init=4, random_state=18_000 + A["id"]).fit(H)
            lab = km.labels_; nl = [km.predict(F) for F in Fx]
            dR, oR, c0 = S180.machine(lab, nl, yhat, S180.K_FINE, L, int(lab[0]))
            part = moore_partition(dR, oR, c0, L)
            plab = np.array([part.get(int(c), -1) for c in lab]); ncls = len(set(part.values()))
            G = np.random.default_rng(21_200).standard_normal((2000, H.shape[1]))
            W = {}; MU = {}; HS = {}
            for c in range(ncls):
                P = H[plab == c]
                if len(P) >= 2:
                    W[c] = mean_width(P, G); MU[c] = P.mean(0); HS[c] = P
            pairs = [(a, b) for a in W for b in W if a < b]
            ratios = {(a, b): float(np.linalg.norm(MU[a] - MU[b]) / (W[a] + W[b] + 1e-12)) for a, b in pairs}
            index = min(ratios.values()) if ratios else None
            # Crofton: random affine threshold units
            r2 = np.random.default_rng(21_201); D = r2.standard_normal((4096, H.shape[1])); D /= np.linalg.norm(D, axis=1, keepdims=True)
            m0 = H.mean(0); R = float(np.linalg.norm(H - m0, axis=1).max()); b = r2.uniform(-R, R, 4096)
            crof = []
            for c in W:
                proj = (HS[c] - m0) @ D.T - b; s = proj > 0
                crof.append([W[c], float((s.any(0) & ~s.all(0)).mean())])
            # depth vs separation for exact models: map extracted class -> true Nerode class via product BFS
            depth_pairs = []
            if exact[(A["id"], tag)]:
                cmap = {}; seen = {(s0, c0)}; dq = deque([(s0, c0)])
                while dq:
                    q, c = dq.popleft(); cmap.setdefault(part[c], cls[q])
                    for x in range(L):
                        q2, c2 = Dl[x][q], dR[c][x]
                        if (q2, c2) not in seen:
                            seen.add((q2, c2)); dq.append((q2, c2))
                rep = {}
                for q in st:
                    rep.setdefault(cls[q], q)
                for (a, b2), rr in ratios.items():
                    if a in cmap and b2 in cmap and cmap[a] != cmap[b2]:
                        depth_pairs.append([float(k[rep[cmap[a]], rep[cmap[b2]]]), rr])
            row = {"id": A["id"], "model": tag, "exact": bool(exact[(A["id"], tag)]), "stable": bool(stable[(A["id"], tag)]),
                   "n_classes": ncls, "index": index, "crofton": crof, "depth_pairs": depth_pairs}
            rows.append(row); print({kk: v for kk, v in row.items() if kk not in ("crofton", "depth_pairs")}, flush=True)
    (RAW / "rows.json").write_text(json.dumps(rows))


def analyse():
    from scipy.stats import spearmanr
    from sklearn.metrics import roc_auc_score
    R = json.loads((RAW / "rows.json").read_text()); R = [r for r in R if r["index"] is not None]
    y = [int(r["exact"]) for r in R]; s = [r["index"] for r in R]
    auc = float(roc_auc_score(y, s)); thr = max(r["index"] for r in R if not r["exact"])
    missed = [r for r in R if r["exact"] and not r["stable"]]; rescued = sum(r["index"] > thr for r in missed)
    C = np.array([c for r in R for c in r["crofton"]]); rho_c = float(spearmanr(C[:, 0], C[:, 1]).correlation)
    Dp = np.array([p for r in R for p in r["depth_pairs"] if np.isfinite(p[0])]); rho_d = float(spearmanr(Dp[:, 0], Dp[:, 1]).correlation)
    by_depth = {int(d): float(np.median(Dp[Dp[:, 0] == d, 1])) for d in sorted(set(Dp[:, 0]))}
    res = {"n_models": len(R), "auc": auc, "threshold": thr, "n_missed_by_certificate": len(missed), "rescued": int(rescued),
           "rho_crofton": rho_c, "n_depth_pairs": int(len(Dp)), "rho_depth_ratio": rho_d, "median_ratio_by_depth": by_depth,
           "index_exact_median": float(np.median([r["index"] for r in R if r["exact"]])),
           "index_inexact": sorted(r["index"] for r in R if not r["exact"])}
    res["verdicts"] = {"H212.1": "HELD" if auc >= 0.80 else ("BROKEN" if auc <= 0.60 else "NEITHER"),
                       "H212.2": "HELD" if rescued >= 2 else ("BROKEN" if rescued == 0 else "NEITHER"),
                       "H212.3": "HELD" if rho_c >= 0.9 else ("BROKEN" if rho_c < 0.7 else "NEITHER"),
                       "H212.4": "HELD" if rho_d <= -0.30 else ("BROKEN" if rho_d >= 0 else "NEITHER")}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
