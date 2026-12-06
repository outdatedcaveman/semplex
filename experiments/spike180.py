"""Spike 180 (pre-registered in SPIKE_180_REPORT.md): automaton extraction from GRU hidden states by Nerode refinement.

  python -m experiments.spike180 run | analyse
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
from experiments import spike87 as S87

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike180_raw"
OUT = ROOT / "experiments" / "results" / "spike180.json"
N_SEQ, T, K_FINE = 400, 30, 48


def reachable(Dl, s0):
    seen = {s0}; dq = deque([s0])
    while dq:
        q = dq.popleft()
        for x in range(Dl.shape[0]):
            if Dl[x][q] not in seen:
                seen.add(Dl[x][q]); dq.append(Dl[x][q])
    return sorted(seen)


def classes(Dl, O, states):
    k = S167.nerode(Dl, O); cls = {}; reps = []
    for q in states:
        for i, r in enumerate(reps):
            if np.isinf(k[q, r]):
                cls[q] = i; break
        else:
            cls[q] = len(reps); reps.append(q)
    return cls, k


def moore_min(delta, out, c0):
    """delta: dict c -> list of successors; out: dict c -> 0/1. Returns number of classes of the reachable part."""
    R = set([c0]); dq = deque([c0])
    while dq:
        c = dq.popleft()
        for d in delta[c]:
            if d not in R:
                R.add(d); dq.append(d)
    R = sorted(R); part = {c: out[c] for c in R}
    while True:
        sig = {c: (part[c],) + tuple(part[d] for d in delta[c]) for c in R}
        ids = {}; new = {c: ids.setdefault(sig[c], len(ids)) for c in R}
        if len(set(new.values())) == len(set(part.values())):
            return len(set(new.values()))
        part = new


def equivalent(Dl, O, s0, delta, out, c0):
    seen = {(s0, c0)}; dq = deque([(s0, c0)])
    while dq:
        q, c = dq.popleft()
        for x in range(Dl.shape[0]):
            q2, c2 = Dl[x][q], delta[c][x]
            if O[q2] != out[c2]:
                return False
            if (q2, c2) not in seen:
                seen.add((q2, c2)); dq.append((q2, c2))
    return True


def acc_long(Dl, O, s0, delta, out, c0, seed, n=1000, T_=60):
    rng = np.random.default_rng(seed); X = rng.integers(0, Dl.shape[0], (n, T_)); ok = 0
    for b in range(n):
        q, c = s0, c0
        for x in X[b]:
            q, c = Dl[x][q], delta[c][x]; ok += O[q] == out[c]
    return ok / (n * T_)


def machine(lab, nxt_lab, yhat, K, L, c0_lab):
    """Majority outputs and transitions from point labels."""
    out = {}; delta = {}
    for c in range(K):
        idx = lab == c
        out[c] = int(round(yhat[idx].mean())) if idx.any() else 0
        delta[c] = [int(np.bincount(nxt_lab[x][idx], minlength=K).argmax()) if idx.any() else c for x in range(L)]
    return delta, out, c0_lab


def run():
    import torch
    from sklearn.cluster import KMeans
    from sklearn.metrics import silhouette_score
    from experiments.spike60 import build
    torch.set_num_threads(2); RAW.mkdir(parents=True, exist_ok=True); rows = []
    for A in json.load(open(S87.PRED))["automata"]:
        Dl, O = S109.automaton(A); L = Dl.shape[0]; s0 = A["s0"]; st = reachable(Dl, s0); cls, k = classes(Dl, O, st); n_true = len(set(cls.values()))
        for tag in ("gru_a", "gru_b"):
            mdl = build("gru", L, 1); mdl.load_state_dict(torch.load(S113.RAW / f"{A['id']}_{tag}.pt")); mdl.eval()
            rng = np.random.default_rng(18_000 + A["id"]); X = rng.integers(0, L, (N_SEQ, T)); Q = np.zeros((N_SEQ, T), int)
            for b in range(N_SEQ):
                q = s0
                for t in range(T):
                    q = Dl[X[b, t]][q]; Q[b, t] = q
            with torch.no_grad():
                Hh = mdl.hidden(torch.tensor(X)); logits = mdl.h(Hh)[..., 0].numpy()
                acc = float(np.mean((logits > 0) == (O[Q] == 1)))
                H = np.vstack([np.zeros((1, Hh.shape[-1])), Hh.reshape(-1, Hh.shape[-1]).numpy()]).astype(np.float32)
                yhat = (mdl.h(torch.tensor(H, dtype=torch.float32))[:, 0].numpy() > 0).astype(float)
                Fx = [mdl.hidden(torch.full((len(H), 1), x, dtype=torch.long), torch.tensor(H, dtype=torch.float32)[None])[:, 0].numpy().astype(np.float32) for x in range(L)]
            Qp = np.concatenate([[-1], Q.ravel()])  # -1 = initial point (no true state label used)
            r = {"id": A["id"], "model": tag, "n_true": n_true, "acc30": acc}
            km = KMeans(K_FINE, n_init=4, random_state=18_000 + A["id"]).fit(H)
            lab = km.labels_; nl = [km.predict(F) for F in Fx]
            dR, oR, c0 = machine(lab, nl, yhat, K_FINE, L, int(lab[0]))
            r["R_exact"] = equivalent(Dl, O, s0, dR, oR, c0); r["R_size"] = moore_min(dR, oR, c0)
            r["R_acc60"] = acc_long(Dl, O, s0, dR, oR, c0, 18_100 + A["id"])
            sub = np.random.default_rng(1).choice(len(H), min(3000, len(H)), replace=False); best = (-2, None)
            for kk in range(2, 13):
                m = KMeans(kk, n_init=4, random_state=18_000 + A["id"]).fit(H)
                s = silhouette_score(H[sub], m.labels_[sub])
                if s > best[0]:
                    best = (s, m)
            for nm, m in (("B", best[1]), ("O", KMeans(n_true, n_init=4, random_state=18_000 + A["id"]).fit(H))):
                lb = m.labels_; nlb = [m.predict(F) for F in Fx]; Kb = m.n_clusters
                d, o, cc = machine(lb, nlb, yhat, Kb, L, int(lb[0]))
                r[f"{nm}_k"] = int(Kb); r[f"{nm}_exact"] = equivalent(Dl, O, s0, d, o, cc); r[f"{nm}_acc60"] = acc_long(Dl, O, s0, d, o, cc, 18_100 + A["id"])
                if nm == "B":
                    C = np.array([cls[q] if q >= 0 else -1 for q in Qp]); maj = {}
                    for a in range(n_true):
                        maj[a] = int(np.bincount(lb[C == a], minlength=Kb).argmax()) if (C == a).any() else -1
                    rep = {a: next(q for q in st if cls[q] == a) for a in range(n_true)}; pairs = []
                    for a in range(n_true):
                        for b2 in range(a + 1, n_true):
                            if maj[a] >= 0 and maj[b2] >= 0:
                                pairs.append([float(k[rep[a], rep[b2]]), int(maj[a] == maj[b2])])
                    r["B_pairs"] = pairs
            rows.append(r); print({kk: v for kk, v in r.items() if kk != "B_pairs"}, flush=True)
    (RAW / "rows.json").write_text(json.dumps(rows))


def analyse():
    from sklearn.metrics import roc_auc_score
    R = json.loads((RAW / "rows.json").read_text()); G = [r for r in R if r["acc30"] >= 0.95]
    nR = sum(r["R_exact"] for r in G); nB = sum(r["B_exact"] for r in G); nO = sum(r["O_exact"] for r in G)
    under = sum(r["B_k"] < r["n_true"] for r in G)
    P = np.array([p for r in R for p in r["B_pairs"]]) if any(r["B_pairs"] for r in R) else np.zeros((0, 2))
    n_merged = int(P[:, 1].sum()) if len(P) else 0
    auc = float(roc_auc_score(P[:, 1], P[:, 0])) if n_merged and n_merged < len(P) else None
    h1 = "HELD" if nR >= 26 else ("BROKEN" if nR <= 16 else "NEITHER")
    h2 = "BROKEN" if nB >= nR else ("HELD" if nB <= nR - 8 and under >= 16 else "NEITHER")
    h3 = "NO VERDICT" if n_merged < 20 else ("HELD" if auc >= 0.70 else ("BROKEN" if auc <= 0.55 else "NEITHER"))
    res = {"n_models": len(R), "n_guarded": len(G), "R_exact": nR, "B_exact": nB, "O_exact": nO, "B_undercount": under,
           "median_R_size_minus_true": float(np.median([r["R_size"] - r["n_true"] for r in G])) if G else None,
           "mean_acc60": {m: float(np.mean([r[f"{m}_acc60"] for r in G])) for m in "RBO"} if G else None,
           "n_pairs": int(len(P)), "n_merged": n_merged, "auc_depth_merged": auc,
           "verdicts": {"H180.1": h1, "H180.2": h2, "H180.3": h3}, "rows": R}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps({k: v for k, v in res.items() if k != "rows"}, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
