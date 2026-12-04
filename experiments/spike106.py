"""Spike 106 (pre-registered in SPIKE_106_REPORT.md): is the initial kernel causal for the Occam pull? Align a
width-8 tanh net at initialisation to a random deeper guide (no labels), after Subramaniam, Katz & Cheung,
arXiv:2611.34816, then train as Spike 36.

  python -m experiments.spike106 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike36 as S36

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike106_raw"
OUT = ROOT / "experiments" / "results" / "spike106.json"
n, K, M, SEEDS, N_TASKS, ALIGN_STEPS, TRAIN_STEPS = 6, 64, 8, 10, 100, 500, 3000
ARMS = ("standard", "deep_guide", "same_guide")


def tasks():
    occ = json.loads((S36.RAW / "occam_n6.json").read_text())
    keep = [o for o in occ if o["cost"] == 3][:N_TASKS]
    return [(o["f"], o["care"]) for o in keep], keep


def guide_features(arm, B, g):
    import torch
    XS = torch.tensor((2 * S36.pts(n) - 1), dtype=torch.float32)
    widths = [32, 32, 32, 32] if arm == "deep_guide" else [8]
    h = XS.unsqueeze(0).expand(B, K, n)
    for w in widths:
        Wt = torch.randn(B, h.shape[2], w, generator=g) * (1.0 / np.sqrt(h.shape[2])) * 1.5
        bt = torch.randn(B, 1, w, generator=g) * 0.5
        h = torch.tanh(h @ Wt + bt)
    return h


def cka(A, Bm):
    """Linear CKA between batched feature matrices (B, K, d1) and (B, K, d2)."""
    import torch
    A = A - A.mean(1, keepdim=True); Bm = Bm - Bm.mean(1, keepdim=True)
    Ka, Kb = A @ A.transpose(1, 2), Bm @ Bm.transpose(1, 2)
    return (Ka * Kb).sum((1, 2)) / (Ka.norm(dim=(1, 2)) * Kb.norm(dim=(1, 2)) + 1e-12)


def run_arm(arm, TK, seed):
    import torch
    torch.manual_seed(seed); g = torch.Generator().manual_seed(seed)
    XS = torch.tensor((2 * S36.pts(n) - 1), dtype=torch.float32)
    Y = torch.tensor([[(f >> x) & 1 for x in range(K)] for f, _ in TK for _ in range(SEEDS)], dtype=torch.float32)
    C = torch.tensor([[(c >> x) & 1 for x in range(K)] for _, c in TK for _ in range(SEEDS)], dtype=torch.float32)
    B = len(Y)
    rng = np.random.default_rng(seed)       # the same initial draw in every arm
    W1 = torch.tensor(rng.normal(0, 0.5, (B, n, M)), dtype=torch.float32, requires_grad=True)
    b1 = torch.tensor(rng.normal(0, 0.5, (B, 1, M)), dtype=torch.float32, requires_grad=True)
    W2 = torch.tensor(rng.normal(0, 0.5, (B, M, 1)), dtype=torch.float32, requires_grad=True)
    b2 = torch.zeros(B, 1, 1, requires_grad=True)
    hid = lambda: torch.tanh(XS @ W1 + b1)
    c0 = c1 = None
    if arm != "standard":
        G = guide_features(arm, B, g)
        opt = torch.optim.Adam([W1, b1], lr=0.01)
        c0 = float(cka(hid(), G).mean())
        for _ in range(ALIGN_STEPS):
            loss = -cka(hid(), G).sum(); opt.zero_grad(); loss.backward(); opt.step()
        c1 = float(cka(hid(), G).mean())
    K0 = hid().detach()
    opt = torch.optim.AdamW([W1, b1, W2, b2], lr=0.03, weight_decay=0.03)
    for _ in range(TRAIN_STEPS):
        z = (hid() @ W2 + b2).squeeze(2)
        loss = (torch.nn.functional.binary_cross_entropy_with_logits(z, Y, reduction="none") * C).sum(1) / C.sum(1)
        opt.zero_grad(); loss.sum().backward(); opt.step()
    with torch.no_grad():
        z = (hid() @ W2 + b2).squeeze(2); out = (z >= 0)
        fit = ((out == Y.bool()) | (C == 0)).all(1)
    return out.numpy(), fit.numpy(), c0, c1, K0.numpy()


def run():
    RAW.mkdir(parents=True, exist_ok=True)
    TK, occ = tasks()
    for arm in ARMS:
        out, fit, c0, c1, _ = run_arm(arm, TK, 10_600)
        (RAW / f"{arm}.json").write_text(json.dumps({"out": out.astype(int).tolist(), "fit": fit.tolist(), "cka_before": c0, "cka_after": c1}))
        print(arm, "fit", float(fit.mean()), "cka", c0, c1, flush=True)


def analyse():
    TK, occ = tasks(); Th = S36.ntk(n, "tanh"); res = {"arms": {}}
    for arm in ARMS:
        D = json.loads((RAW / f"{arm}.json").read_text()); out = np.array(D["out"], bool); fit = np.array(D["fit"], bool)
        ao = ak = tot = 0
        for i, ((f, c), o) in enumerate(zip(TK, occ)):
            h = np.array([not (c >> x) & 1 for x in range(K)]); kp = S36.kpred(Th, n, f, c)[h]
            pm = np.array(o["preds"], float).mean(0)[h]; op = np.where(pm > 0.5, True, np.where(pm < 0.5, False, kp))
            for j in range(SEEDS):
                b = i * SEEDS + j
                if fit[b]:
                    ao += (out[b][h] == op).sum(); ak += (out[b][h] == kp).sum(); tot += h.sum()
        res["arms"][arm] = {"fit": float(fit.mean()), "agree_occam": ao / tot, "agree_kernel": ak / tot,
                            "cka_before": D["cka_before"], "cka_after": D["cka_after"]}
    A = res["arms"]; d = A["deep_guide"]["agree_occam"] - A["standard"]["agree_occam"]
    ctrl = abs(A["same_guide"]["agree_occam"] - A["standard"]["agree_occam"])
    res["delta_deep"] = d; res["delta_same"] = A["same_guide"]["agree_occam"] - A["standard"]["agree_occam"]
    v1 = "HELD" if abs(d) >= 0.02 and abs(d) >= 2 * ctrl else "BROKEN" if abs(d) < 0.005 else "NEITHER"
    v2 = "HELD" if d >= 0.02 else "BROKEN" if d <= 0 else "NEITHER"
    res["verdicts"] = {"H106.1": v1, "H106.2": v2}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
