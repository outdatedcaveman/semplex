"""Spike 150 (pre-registered in SPIKE_150_REPORT.md): replication of Spike 42 part A (P150) in numpy with an init null.

  python -m experiments.spike150 run | analyse
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike150_raw"
OUT = ROOT / "experiments" / "results" / "spike150.json"
WIDTHS, SEEDS, STEPS = (4, 8, 16, 32), 20, 800
P = ((np.arange(256)[:, None] >> np.arange(8)[None, :]) & 1).astype(float); X = 2 * P - 1
C = (P[:, 0].astype(int) ^ P[:, 1].astype(int) ^ P[:, 2].astype(int) ^ P[:, 3].astype(int)).astype(float)
G = ((P[:, 4].astype(int) | P[:, 5].astype(int)) ^ (P[:, 6].astype(int) & P[:, 7].astype(int))).astype(float)
Y = C * G


def r2(H, t):
    A = np.c_[H, np.ones(len(H))]; coef = np.linalg.lstsq(A, t, rcond=None)[0]
    return max(0.0, 1 - np.mean((t - A @ coef) ** 2) / np.var(t))


def unit(H, t):
    t = t - t.mean(); Hc = H - H.mean(0); n = np.linalg.norm(Hc, axis=0)
    return float(np.max(np.abs(Hc.T @ t)[n > 1e-12] / (n[n > 1e-12] * np.linalg.norm(t))))


def train(W, seed):
    rng = np.random.default_rng(seed)
    p = {"W1": rng.normal(0, 1 / np.sqrt(8), (8, W)), "b1": np.zeros(W), "W2": rng.normal(0, 1 / np.sqrt(W), W), "b2": np.zeros(1)}
    H0 = np.tanh(X @ p["W1"] + p["b1"])
    m = {k: np.zeros_like(v) for k, v in p.items()}; v = {k: np.zeros_like(x) for k, x in p.items()}
    for t in range(1, STEPS + 1):
        H = np.tanh(X @ p["W1"] + p["b1"]); z = H @ p["W2"] + p["b2"]
        dz = (1 / (1 + np.exp(-z)) - Y) / len(Y)
        g = {"W2": H.T @ dz + 2e-4 * p["W2"], "b2": np.array([dz.sum()])}
        dh = np.outer(dz, p["W2"]) * (1 - H * H)
        g["W1"] = X.T @ dh + 2e-4 * p["W1"]; g["b1"] = dh.sum(0)
        for k in p:
            m[k] = 0.9 * m[k] + 0.1 * g[k]; v[k] = 0.999 * v[k] + 0.001 * g[k] ** 2
            p[k] = p[k] - 0.03 * (m[k] / (1 - 0.9 ** t)) / (np.sqrt(v[k] / (1 - 0.999 ** t)) + 1e-8)
    H = np.tanh(X @ p["W1"] + p["b1"]); acc = float(np.mean(((H @ p["W2"] + p["b2"]) >= 0) == Y.astype(bool)))
    return {"acc": acc, "unit": unit(H, C), "r2": r2(H, C), "r2_init": r2(H0, C), "unit_init": unit(H0, C)}


def run():
    RAW.mkdir(parents=True, exist_ok=True)
    rows = {str(W): [train(W, 15_000 + W + 1000 * s) for s in range(SEEDS)] for W in WIDTHS}
    (RAW / "rows.json").write_text(json.dumps(rows)); print({W: round(np.mean([r["acc"] for r in R]), 3) for W, R in rows.items()})


def analyse():
    R = json.loads((RAW / "rows.json").read_text())
    res = {"widths": {W: {k: float(np.mean([r[k] for r in rows])) for k in rows[0]} for W, rows in R.items()}}
    w8, w32 = res["widths"]["8"], res["widths"]["32"]
    v = {"H150.1": "HELD" if w32["unit"] <= w8["unit"] - 0.03 else "BROKEN" if w32["unit"] >= w8["unit"] else "NEITHER",
         "H150.2": "HELD" if w32["r2"] >= 0.9 and w32["r2"] >= w8["r2"] + 0.15 else "BROKEN" if w32["r2"] <= w8["r2"] else "NEITHER",
         "H150.3": "HELD" if w32["r2"] - w32["r2_init"] >= 0.2 else "BROKEN" if w32["r2"] - w32["r2_init"] <= 0.05 else "NEITHER"}
    res["verdicts"] = v
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
