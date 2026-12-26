"""Spike 159 (pre-registered in SPIKE_159_REPORT.md): finer LP dictionary; width-32 nets at n = 4.

  python -m experiments.spike159 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

from experiments import spike36 as S36
from experiments import spike139 as S139
from experiments import spike155 as S155

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike159_raw"
OUT = ROOT / "experiments" / "results" / "spike159.json"
K = 16


def fine_dictionary(ndir=16_000, scales=(0.5, 1.0, 2.0, 4.0, 8.0, 16.0)):
    rng = np.random.default_rng(15_900); U = rng.standard_normal((ndir, 5)); U /= np.linalg.norm(U, axis=1, keepdims=True)
    XA = np.c_[S139.XS, np.ones(K)]
    return np.concatenate([np.tanh(r * (XA @ U.T)) for r in scales], 1), np.concatenate([np.full(ndir, r) for r in scales])


def run():
    RAW.mkdir(parents=True, exist_ok=True); T = S139.make_tasks(S139.table()); TK = [(f, c) for f, c, _ in T]
    if not (RAW / "lp_fine.json").exists():
        Phi, cost = fine_dictionary(); rows = []
        for i, (f, c, _) in enumerate(T):
            fx, val = S155.lp_predict(f, c, Phi, cost); rows.append({"task": i, "f": None if fx is None else fx.tolist(), "norm": val})
            if i % 20 == 0:
                print("lp", i, flush=True)
        (RAW / "lp_fine.json").write_text(json.dumps(rows))
    if not (RAW / "nets32.json").exists():
        out, fit = S36.train(4, TK, "tanh", 10, 32, 0.03, 0.5, 15_910)
        (RAW / "nets32.json").write_text(json.dumps({"out": out.astype(int).tolist(), "fit": fit.tolist()})); print("nets32 fit", float(fit.mean()))


def mode_match(T, L, nets_out, nets_fit):
    vals = []
    for i, (f, c, _) in enumerate(T):
        if L[i]["f"] is None:
            continue
        held = [x for x in range(K) if not (c >> x) & 1]; fx = np.array(L[i]["f"])
        nets = [int(sum(int(b) << x for x, b in enumerate(nets_out[i * 10 + j]))) if isinstance(nets_out[i * 10 + j], list) else nets_out[i * 10 + j]
                for j in range(10) if nets_fit[i * 10 + j]]
        if not nets:
            continue
        v, cnt = np.unique(nets, return_counts=True); mode = int(v[np.argmax(cnt)])
        tie = [abs(fx[x]) < 1e-6 for x in held]
        match = all(((mode >> x) & 1) == int(fx[x] > 0) for x, t in zip(held, tie) if not t)
        vals.append((0.5 if any(tie) else 1.0) if match else 0.0)
    return float(np.mean(vals))


def analyse():
    T = S139.make_tasks(S139.table()); D = json.loads((S139.RAW / "runs.json").read_text())
    coarse = json.loads((S155.RAW / "lp.json").read_text()); fine = json.loads((RAW / "lp_fine.json").read_text())
    N32 = json.loads((RAW / "nets32.json").read_text())
    res = {"coarse_w8": mode_match(T, coarse, D["nets"], D["nets_fit"]), "fine_w8": mode_match(T, fine, D["nets"], D["nets_fit"]),
           "coarse_w32": mode_match(T, coarse, N32["out"], N32["fit"]), "fine_w32": mode_match(T, fine, N32["out"], N32["fit"]),
           "nets32_fit": float(np.mean(N32["fit"]))}
    best = max(res[k] for k in ("coarse_w8", "fine_w8", "coarse_w32", "fine_w32"))
    res["verdicts"] = {"H159.1": "HELD" if res["fine_w8"] >= res["coarse_w8"] + 0.03 else "BROKEN" if res["fine_w8"] <= res["coarse_w8"] else "NEITHER",
                       "H159.2": "HELD" if res["fine_w32"] >= res["fine_w8"] + 0.03 else "BROKEN" if res["fine_w32"] <= res["fine_w8"] else "NEITHER",
                       "H159.3": "HELD" if best >= 0.85 else "BROKEN" if best <= 0.78 else "NEITHER"}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
