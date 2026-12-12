"""Spike 228 (pre-registered in SPIKE_228_REPORT.md): transformer dictionary = local smoother (TV) vs path norm (T1).

  python -m experiments.spike228 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike139 as S139
from experiments import spike210 as S210
from experiments import spike221 as S221

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike228_raw"
OUT = ROOT / "experiments" / "results" / "spike228.json"
NT, SEEDS, D, FF, STEPS, n, K = 100, 5, 32, 64, 1500, 4, 16


def run():
    import torch
    torch.manual_seed(22_800); torch.set_num_threads(2); RAW.mkdir(parents=True, exist_ok=True)
    T = json.loads((S139.RAW / "runs.json").read_text())["tasks"][:NT]; B = NT * SEEDS
    bits = torch.tensor([[(x >> i) & 1 for i in range(n)] for x in range(K)])                       # (16, 4)
    Y = torch.tensor([[(f >> x) & 1 for x in range(K)] for f, _, _ in T for _ in range(SEEDS)], dtype=torch.float32)
    C = torch.tensor([[(c >> x) & 1 for x in range(K)] for _, c, _ in T for _ in range(SEEDS)], dtype=torch.float32)
    P = lambda *s: torch.nn.Parameter(torch.randn(*s) * (1 / np.sqrt(s[-2] if len(s) > 2 else D)))
    prm = {"emb": torch.nn.Parameter(torch.randn(B, 2, D) * 0.5), "pos": torch.nn.Parameter(torch.randn(B, n, D) * 0.5),
           "out": torch.nn.Parameter(torch.randn(B, D) / np.sqrt(D))}
    for l in range(2):
        for nm in ("q", "k", "v", "o"):
            prm[f"{nm}{l}"] = P(B, D, D)
        prm[f"f1{l}"] = P(B, D, FF); prm[f"f2{l}"] = P(B, FF, D)
    ln = lambda x: (x - x.mean(-1, keepdim=True)) / (x.std(-1, keepdim=True) + 1e-5)

    def forward():
        x = prm["emb"][torch.arange(B)[:, None, None], bits[None].expand(B, K, n)] + prm["pos"][:, None]   # (B,16,4,D)
        for l in range(2):
            h = ln(x)
            q = torch.einsum("bxtd,bde->bxte", h, prm[f"q{l}"]); k = torch.einsum("bxtd,bde->bxte", h, prm[f"k{l}"])
            v = torch.einsum("bxtd,bde->bxte", h, prm[f"v{l}"])
            a = torch.softmax(torch.einsum("bxte,bxse->bxts", q, k) / np.sqrt(D), -1)
            x = x + torch.einsum("bxte,bed->bxtd", torch.einsum("bxts,bxse->bxte", a, v), prm[f"o{l}"])
            x = x + torch.einsum("bxtf,bfd->bxtd", torch.tanh(torch.einsum("bxtd,bdf->bxtf", ln(x), prm[f"f1{l}"])), prm[f"f2{l}"])
        return torch.einsum("bxd,bd->bx", ln(x).mean(2), prm["out"])
    opt = torch.optim.Adam(prm.values(), lr=3e-3)
    for s in range(STEPS):
        z = forward(); loss = (torch.nn.functional.binary_cross_entropy_with_logits(z, Y, reduction="none") * C).sum() / C.sum()
        opt.zero_grad(); loss.backward(); opt.step()
        if s % 300 == 0:
            print(s, float(loss), flush=True)
    with torch.no_grad():
        out = (forward() >= 0).numpy(); fit = ((out == Y.numpy().astype(bool)) | (C.numpy() == 0)).all(1)
    print("fit", float(fit.mean()), flush=True)
    (RAW / "tf_nets.json").write_text(json.dumps({"nets": S139.bits(out).tolist(), "fit": fit.tolist()}))


EDGES = [(x, x ^ (1 << i)) for x in range(K) for i in range(n) if x < x ^ (1 << i)]


def tv(g):
    return sum(((g >> a) & 1) != ((g >> b) & 1) for a, b in EDGES)


def score(rows):
    S210.FEATS.update({"F_PN": lambda c, m: [-c.get("P", 0.0)], "F_TV": lambda c, m: [-float(tv(c["g"])) if "g" in c else 0.0]})
    return {f: S210.heldout(rows, f)[0] for f in ("F_PN", "F_TV")}


def analyse():
    pn = {int(k): v for k, v in json.loads((ROOT / "experiments" / "results" / "spike217_raw" / "pn.json").read_text()).items()}
    tfj = json.loads((RAW / "tf_nets.json").read_text()); fit_rate = float(np.mean(tfj["fit"]))
    tf_rows = [r for r in S221.attach(json.loads((S210.RAW / "rows.json").read_text()), pn) if r["task"] < NT]
    for r in tf_rows:
        i = r["task"]; idx = {c["g"]: t for t, c in enumerate(r["comps"])}; cnt = np.zeros(len(r["comps"]))
        for j in range(SEEDS):
            g = tfj["nets"][i * SEEDS + j]
            if tfj["fit"][i * SEEDS + j] and g in idx:
                cnt[idx[g]] += 1
        r["nets"] = cnt.tolist()
    mlp_rows = [r for r in S221.attach(json.loads((S210.RAW / "rows.json").read_text()), pn) if r["task"] < NT]
    tf, mlp = score(tf_rows), score(mlp_rows)
    d1 = tf["F_TV"] - tf["F_PN"]; d2 = mlp["F_PN"] - mlp["F_TV"]
    res = {"tf_fit_rate": fit_rate, "transformer": tf, "mlp": mlp, "d_tf_TV_minus_PN": d1, "d_mlp_PN_minus_TV": d2,
           "n_tf_runs": float(sum(sum(r["nets"]) for r in tf_rows))}
    r6 = lambda x: round(x, 6)
    res["verdicts"] = {"H228.1": "NO VERDICT" if fit_rate < 0.5 else ("HELD" if r6(d1) >= 0.10 else ("BROKEN" if r6(-d1) >= 0.10 else "NEITHER")),
                       "H228.2": "HELD" if r6(d2) >= 0.10 else ("BROKEN" if d2 <= 0 else "NEITHER")}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
