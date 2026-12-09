"""Spike 204 (pre-registered in SPIKE_204_REPORT.md): drift under turnover bursts (follows Spike 197, whose noise produced no drift).

  python -m experiments.spike197 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np
from scipy.stats import spearmanr

from experiments import spike109 as S109
from experiments import spike113 as S113
from experiments import spike87 as S87

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike204_raw"
OUT = ROOT / "experiments" / "results" / "spike204.json"
DAYS, STEPS_PER_DAY, BURST, LR = 5, 200, 0.15, 1e-3


def states(mdl, A, seed):
    import torch
    Dl, O = S109.automaton(A); L = Dl.shape[0]; X = np.random.default_rng(seed).integers(0, L, (300, 30)); Q = np.zeros(X.shape, int)
    for b in range(300):
        q = A["s0"]
        for t in range(30):
            q = Dl[X[b, t]][q]; Q[b, t] = q
    with torch.no_grad():
        H = mdl.hidden(torch.tensor(X)).numpy()[:, 5:].reshape(-1, 64); acc = float(np.mean((mdl(torch.tensor(X))[..., 0].numpy() > 0) == O[Q]))
    return H, Q[:, 5:].ravel(), acc


def procrustes_r2(A, B):
    """Fit B ≈ (A - mA) R + mB with R orthogonal; return R^2 of rotation and of a general linear map."""
    ma, mb = A.mean(0), B.mean(0); A0, B0 = A - ma, B - mb; U, _, Vt = np.linalg.svd(A0.T @ B0); R = U @ Vt
    sst = (B0 ** 2).sum(); r2_rot = 1 - ((A0 @ R - B0) ** 2).sum() / sst
    W = np.linalg.lstsq(A0, B0, rcond=None)[0]; r2_lin = 1 - ((A0 @ W - B0) ** 2).sum() / sst
    return float(r2_rot), float(r2_lin), R, ma, mb


def run():
    import torch
    from sklearn.linear_model import LogisticRegression
    from experiments.spike60 import build
    torch.set_num_threads(2); RAW.mkdir(parents=True, exist_ok=True)
    for A in json.load(open(S87.PRED))["automata"]:
        fo = RAW / f"a{A['id']}.json"
        if fo.exists():
            continue
        Dl, O = S109.automaton(A); L = Dl.shape[0]; mdl = build("gru", L, 1); mdl.load_state_dict(torch.load(S113.RAW / f"{A['id']}_gru_a.pt"))
        torch.manual_seed(20_400 + A["id"]); rng = np.random.default_rng(20_400 + A["id"]); opt = torch.optim.Adam(mdl.parameters(), lr=LR)
        mdl.eval(); H0, Q0, acc0 = states(mdl, A, 19_750 + A["id"]); qs = np.unique(Q0)
        if len(qs) < 3:
            continue
        mu0 = np.stack([H0[Q0 == q].mean(0) for q in qs]); D0 = np.linalg.norm(mu0[:, None] - mu0[None], axis=-1); iu = np.triu_indices(len(qs), 1)
        tun0 = mu0  # unit tuning: (states, units)
        clf = LogisticRegression(max_iter=2000).fit(H0, Q0)
        for _day in range(DAYS):
            with torch.no_grad():  # turnover burst: every weight perturbed at once
                for p in mdl.parameters():
                    p.add_(BURST * (p.std() if p.numel() > 1 else p.abs().mean()) * torch.randn_like(p))
            for _ in range(STEPS_PER_DAY):  # behaviour restored by retraining on the task
                mdl.train(); X = rng.integers(0, L, (64, 30)); Y = np.zeros((64, 30, 1), np.float32)
                for b in range(64):
                    Y[b, :, 0] = S109.roll(Dl, O, A["s0"], X[b])[1]
                loss = torch.nn.functional.binary_cross_entropy_with_logits(mdl(torch.tensor(X)), torch.tensor(Y)); opt.zero_grad(); loss.backward(); opt.step()
        mdl.eval(); H5, Q5, acc5 = states(mdl, A, 19_750 + A["id"]); mu5 = np.stack([H5[Q5 == q].mean(0) for q in qs])
        D5 = np.linalg.norm(mu5[:, None] - mu5[None], axis=-1)
        tc = [np.corrcoef(tun0[:, u], mu5[:, u])[0, 1] for u in range(64) if tun0[:, u].std() > 1e-6 and mu5[:, u].std() > 1e-6]
        half = len(H5) // 2; both = [i for i, q in enumerate(qs) if (Q5[:half] == q).any()]
        mfit = np.stack([H5[:half][Q5[:half] == qs[i]].mean(0) for i in both])
        r2r, r2l, R, ma, mb = procrustes_r2(mfit, mu0[both])
        Hal = (H5[half:] - ma) @ R + mb
        r = {"id": A["id"], "acc0": acc0, "acc5": acc5, "unit_tuning_corr": float(np.nanmean(tc)), "geom_rho": float(spearmanr(D0[iu], D5[iu])[0]),
             "r2_rot": r2r, "r2_lin": r2l, "dec_raw": float(clf.score(H5[half:], Q5[half:])), "dec_aligned": float(clf.score(Hal, Q5[half:]))}
        fo.write_text(json.dumps(r)); print(r, flush=True)
    rows = [json.loads(p.read_text()) for p in sorted(RAW.glob("a*.json"))]
    (RAW / "rows.json").write_text(json.dumps(rows))


def analyse():
    R = json.loads((RAW / "rows.json").read_text()); md = lambda k: float(np.median([r[k] for r in R]))
    ratio = float(np.median([r["r2_rot"] / max(r["r2_lin"], 1e-9) for r in R])); drift = md("unit_tuning_corr")
    geo = float(np.mean([r["geom_rho"] >= 0.9 for r in R]))
    guard = drift <= 0.5
    v = {"H204.1": "HELD" if guard else "BROKEN",
         "H204.2": "NO VERDICT" if not guard else "HELD" if geo >= 0.75 else "BROKEN" if md("geom_rho") <= 0.6 else "NEITHER",
         "H204.3": "NO VERDICT" if not guard else "HELD" if ratio >= 0.9 else "BROKEN" if ratio <= 0.7 else "NEITHER",
         "H204.4": "NO VERDICT" if not guard else "HELD" if md("dec_aligned") >= 0.95 else "BROKEN" if md("dec_aligned") <= md("dec_raw") else "NEITHER"}
    res = {"n": len(R), "median_unit_tuning_corr": drift, "median_geom_rho": md("geom_rho"), "share_geom_ge_0.9": geo, "median_rot_over_lin": ratio,
           "median_dec_raw": md("dec_raw"), "median_dec_aligned": md("dec_aligned"), "median_acc5": md("acc5"), "verdicts": v, "rows": R}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps({k: x for k, x in res.items() if k != "rows"}, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
