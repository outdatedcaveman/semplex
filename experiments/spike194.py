"""Spike 194 (pre-registered in SPIKE_194_REPORT.md): does the circuit share p predict the seed share q (A4)?

  python -m experiments.spike194 run
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np
from scipy.optimize import minimize

from experiments import spike36 as S36
from experiments import spike50 as S50

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "experiments" / "results" / "spike194.json"
SEEDS = S50.SEEDS


def margins(K, n, f, care):
    seen = [x for x in range(1 << n) if (care >> x) & 1]; y = np.array([(f >> x) & 1 for x in range(1 << n)], float)
    Kss = K[np.ix_(seen, seen)]; a = np.linalg.solve(Kss + 1e-3 * np.trace(Kss) / len(seen) * np.eye(len(seen)), 2 * y[seen] - 1)
    return K[:, seen] @ a


def cell_data(cell):
    n, _ = S50.CELLS[cell]; Kn = 1 << n; T = S50.tasks(cell); occ = json.loads((S50.RAW / f"occam_{cell}.json").read_text())
    D = np.load(S50.RAW / f"nets_{cell}.npz"); out = np.unpackbits(D["out"], axis=1)[:, :Kn].astype(bool); fit = D["fit"]
    Th = S36.ntk(n, "tanh", samples=100_000 if n >= 10 else 400_000); rows = []
    for i, ((f, c), o) in enumerate(zip(T, occ)):
        if o["cost"] is None or o.get("samples", 0) == 0:
            continue
        fs = fit[i * SEEDS:(i + 1) * SEEDS]
        if fs.sum() < 5:
            continue
        q = out[i * SEEDS:(i + 1) * SEEDS][fs].mean(0); held = np.array([not (c >> x) & 1 for x in range(Kn)]); mg = margins(Th, n, f, c)
        rows.append({"task": i, "q": q[held], "p": np.array(o["p"])[held], "m": mg[held]})
    return rows


def run():
    res = {"cells": {}}; ok = []
    for cell in S50.CELLS:
        R = cell_data(cell); h = len(R) // 2; cal, ev = R[:h], R[h:]
        mc = np.concatenate([r["m"] for r in cal]); qc = np.concatenate([r["q"] for r in cal])
        sig = lambda w, m: 1 / (1 + np.exp(-(w[0] * m + w[1])))
        w = minimize(lambda w: np.abs(sig(w, mc) - qc).mean(), [1.0, 0.0], method="Nelder-Mead").x
        q = np.concatenate([r["q"] for r in ev]); p = np.concatenate([r["p"] for r in ev]); m = np.concatenate([r["m"] for r in ev])
        mae = {"p_circuit": float(np.abs(p - q).mean()), "kernel_sign": float(np.abs((m > 0) - q).mean()), "kernel_calibrated": float(np.abs(sig(w, m) - q).mean())}
        res["cells"][cell] = {"n_cal_tasks": h, "n_eval_tasks": len(ev), "n_points": int(len(q)), "mae": mae}
        ok.append(mae["p_circuit"] <= 0.10 and mae["p_circuit"] < min(mae["kernel_sign"], mae["kernel_calibrated"])); print(cell, mae, flush=True)
    C = res["cells"].values(); worse = sum(c["mae"]["p_circuit"] >= min(c["mae"]["kernel_sign"], c["mae"]["kernel_calibrated"]) for c in C)
    res["verdicts"] = {"H194.1": "HELD" if all(ok) else "BROKEN" if worse >= 2 or any(c["mae"]["p_circuit"] >= 0.20 for c in C) else "NEITHER"}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run}[sys.argv[1]]()
