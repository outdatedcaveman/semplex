"""Dynamical U1 Width-Concentration & NTK Alignment Sweep (Round 2027-01-02b).

Follows directly from Round 2027-01-02a's refutation of static Coarea-Bessel prior
entropy and naive PN_2->PN_1 swap. Tests the DYNAMICAL explanation across:
  - Widths W in {4, 8, 16, 32, 64}
  - Activations in {relu, tanh, gelu}
  - Optimizers in {gd, adam, signgd}
  - 5 seeds x 160 networks per cell (matched init output scale)

For each cell measures:
  - n_unique, entropy_nats, dominant_mode_frac, top3_mass
  - mean empirical NTK alignment cos(K_0, K_T) (directly measuring lazy-kernel collapse!)
  - Boltzmann slope beta_pn2 & R^2 against common reference PN_2
  - Correlation across all valid cells between beta_pn2 and {log(W), dominant_mode_frac,
    entropy_nats, ntk_cos}, testing which mechanism actually explains beta drift!
"""
from __future__ import annotations

import json
import math
import time
from pathlib import Path
from typing import Dict, List

import numpy as np


def _all_bool_cube(n: int = 4) -> np.ndarray:
    bits = np.arange(1 << n)[:, None]
    shifts = np.arange(n - 1, -1, -1)[None, :]
    return np.where(((bits >> shifts) & 1) == 1, 1.0, -1.0)


def _act_and_deriv(pre: np.ndarray, name: str):
    if name == "relu":
        return np.maximum(pre, 0.0), (pre > 0.0).astype(np.float64)
    if name == "tanh":
        h = np.tanh(pre)
        return h, 1.0 - h * h
    if name == "gelu":
        # Tanh approximation of GELU (exact smooth derivative)
        c = math.sqrt(2.0 / math.pi)
        u = c * (pre + 0.044715 * (pre ** 3))
        th = np.tanh(u)
        du = c * (1.0 + 3.0 * 0.044715 * (pre ** 2))
        h = 0.5 * pre * (1.0 + th)
        dh = 0.5 * (1.0 + th) + 0.5 * pre * (1.0 - th * th) * du
        return h, dh
    raise ValueError(name)


def _empirical_ntk_cos(W: np.ndarray, a: np.ndarray, X: np.ndarray, act_name: str) -> np.ndarray:
    """Compute per-net empirical NTK matrix K (B_sub, m, m) for small subset B_sub."""
    pre = np.einsum("bwd,md->bwm", W, X)
    h, dh = _act_and_deriv(pre, act_name)
    # K_a = h^T h (B, m, m)
    Ka = np.einsum("bwm,bwn->bmn", h, h)
    # K_w = (a^2 * dh)^T (dh) * (X X^T)
    aw = (a[:, :, None] * dh)
    G = X @ X.T  # (m, m)
    Kw = np.einsum("bwm,bwn->bmn", aw, aw) * G[None, :, :]
    return Ka + Kw


def _run_cell(
    X_all: np.ndarray,
    idx_tr: np.ndarray,
    y_tr: np.ndarray,
    width: int,
    act_name: str,
    opt: str,
    n_nets: int = 160,
    seeds: List[int] = (11, 23, 37, 53, 71),
    steps: int = 300,
) -> dict:
    X_tr = X_all[idx_tr]
    m = len(X_tr)
    counts: Dict[str, int] = {}
    pn2_min: Dict[str, float] = {}
    ntk_cos_vals: List[float] = []
    n_valid = 0

    if opt == "adam":
        lr = 0.04
    elif opt == "signgd":
        lr = 0.015
    elif opt == "gd":
        lr = 0.25
    else:
        raise ValueError(opt)

    for s in seeds:
        rng = np.random.default_rng(s + 100 * width + 10000 * ["relu", "tanh", "gelu"].index(act_name) + 1000 * ["gd", "adam", "signgd"].index(opt))
        B = n_nets // len(seeds)
        W = rng.normal(0.0, 0.5, size=(B, width, 4))
        a = rng.normal(0.0, 0.08 / math.sqrt(width), size=(B, width))
        # Measure initial NTK on first 8 nets of the seed (cheap!)
        K0 = _empirical_ntk_cos(W[:8], a[:8], X_tr, act_name)

        ma = np.zeros_like(a); va = np.zeros_like(a)
        mW = np.zeros_like(W); vW = np.zeros_like(W)
        for t in range(1, steps + 1):
            pre = np.einsum("bwd,md->bwm", W, X_tr)
            h, dh = _act_and_deriv(pre, act_name)
            pred = np.einsum("bw,bwm->bm", a, h)
            sig = 1.0 / (1.0 + np.exp(np.clip(y_tr[None, :] * pred, -30.0, 30.0)))
            dout = -(y_tr[None, :] * sig) / m
            ga = np.einsum("bm,bwm->bw", dout, h)
            gW = np.einsum("bwm,md->bwd", dout[:, None, :] * a[:, :, None] * dh, X_tr)
            if opt == "gd":
                a -= lr * ga; W -= lr * gW
            elif opt == "signgd":
                a -= lr * np.sign(ga); W -= lr * np.sign(gW)
            else:
                ma = 0.9 * ma + 0.1 * ga; va = 0.999 * va + 0.001 * (ga * ga)
                mW = 0.9 * mW + 0.1 * gW; vW = 0.999 * vW + 0.001 * (gW * gW)
                bc1, bc2 = 1.0 - 0.9 ** t, 1.0 - 0.999 ** t
                a -= lr * (ma / bc1) / (np.sqrt(va / bc2) + 1e-8)
                W -= lr * (mW / bc1) / (np.sqrt(vW / bc2) + 1e-8)

        KT = _empirical_ntk_cos(W[:8], a[:8], X_tr, act_name)
        for i in range(8):
            n0 = float(np.linalg.norm(K0[i]))
            nT = float(np.linalg.norm(KT[i]))
            if n0 > 1e-12 and nT > 1e-12:
                ntk_cos_vals.append(float(np.sum(K0[i] * KT[i]) / (n0 * nT)))

        pre_all = np.einsum("bwd,md->bwm", W, X_all)
        h_all, _ = _act_and_deriv(pre_all, act_name)
        out_all = np.einsum("bw,bwm->bm", a, h_all)
        min_marg = np.min(out_all[:, idx_tr] * y_tr[None, :], axis=1)
        ok = min_marg > 1e-6
        n_valid += int(np.sum(ok))
        pn2_arr = np.sum(np.abs(a) * np.linalg.norm(W, axis=2), axis=1)
        for row, p2, mg in zip((out_all[ok] >= 0.0).astype(np.uint8), pn2_arr[ok], min_marg[ok]):
            key = "".join("1" if b else "0" for b in row)
            counts[key] = counts.get(key, 0) + 1
            val = float(p2 / mg)
            pn2_min[key] = min(pn2_min.get(key, float("inf")), val)

    cs = np.array(list(counts.values()), dtype=np.float64)
    ps = cs / cs.sum() if len(cs) else np.array([1.0])
    return {
        "width": width,
        "act": act_name,
        "opt": opt,
        "n_valid": n_valid,
        "n_unique": len(counts),
        "entropy_nats": float(-np.sum(ps * np.log(ps))) if len(cs) else float("nan"),
        "dominant_mode_frac": float(np.max(ps)) if len(cs) else float("nan"),
        "top3_mass": float(np.sum(np.sort(ps)[-3:])) if len(cs) else float("nan"),
        "ntk_cos_mean": float(np.mean(ntk_cos_vals)) if ntk_cos_vals else float("nan"),
        "_counts": counts,
        "_pn2_min": pn2_min,
    }


def _fit_beta(counts: Dict[str, int], ref_pn2: Dict[str, float], min_count: int = 3) -> dict:
    items = [(counts[k], ref_pn2[k]) for k in counts if counts[k] >= min_count and k in ref_pn2]
    if len(items) < 3:
        return {"beta": float("nan"), "r2": float("nan"), "n_funcs": len(items)}
    ys = np.log(np.array([c for c, _ in items], dtype=np.float64))
    xs = np.array([v for _, v in items], dtype=np.float64)
    if np.std(xs) < 1e-12:
        return {"beta": float("nan"), "r2": float("nan"), "n_funcs": len(items)}
    xm, ym = float(np.mean(xs)), float(np.mean(ys))
    slope = float(np.sum((xs - xm) * (ys - ym)) / np.sum((xs - xm) ** 2))
    pred = ym + slope * (xs - xm)
    r2 = 1.0 - float(np.sum((ys - pred) ** 2)) / max(float(np.sum((ys - ym) ** 2)), 1e-12)
    return {"beta": -slope, "r2": r2, "n_funcs": len(items)}


def _corr(xs: List[float], ys: List[float]) -> float:
    x = np.array(xs, dtype=np.float64); y = np.array(ys, dtype=np.float64)
    m = np.isfinite(x) & np.isfinite(y)
    if np.sum(m) < 3 or np.std(x[m]) < 1e-12 or np.std(y[m]) < 1e-12:
        return float("nan")
    return float(np.corrcoef(x[m], y[m])[0, 1])


def run_all(save_path: Path) -> dict:
    t0 = time.perf_counter()
    X_all = _all_bool_cube(4)
    idx_tr = np.array([0, 1, 2, 7, 11, 14], dtype=np.int64)
    y_tr = X_all[idx_tr, 0].copy()

    widths = [4, 8, 16, 32, 64]
    acts = ["relu", "tanh", "gelu"]
    opts = ["gd", "adam", "signgd"]

    raw_cells = []
    common_pn2: Dict[str, float] = {}
    for act in acts:
        for opt in opts:
            for W in widths:
                c = _run_cell(X_all, idx_tr, y_tr, W, act, opt)
                raw_cells.append(c)
                for k, v in c["_pn2_min"].items():
                    common_pn2[k] = min(common_pn2.get(k, float("inf")), v)
            sub = [c for c in raw_cells if c["act"] == act and c["opt"] == opt]
            print(
                f"  {act:<4}/{opt:<6}: ent={[round(x['entropy_nats'],2) for x in sub]} "
                f"dom={[round(x['dominant_mode_frac'],2) for x in sub]} "
                f"ntk={[round(x['ntk_cos_mean'],2) for x in sub]}",
                flush=True,
            )

    cells = []
    for c in raw_cells:
        fb = _fit_beta(c["_counts"], common_pn2, min_count=3)
        row = {k: v for k, v in c.items() if not k.startswith("_")}
        row["beta_pn2"] = fb["beta"]
        row["r2_pn2"] = fb["r2"]
        row["n_funcs_fit"] = fb["n_funcs"]
        cells.append(row)

    # Global dynamical correlations across cells with valid beta_pn2
    valid_b = [r for r in cells if math.isfinite(r["beta_pn2"]) and r["r2_pn2"] >= 0.0]
    relu_cells = [r for r in cells if r["act"] == "relu"]
    correlations = {
        "n_valid_beta_cells": len(valid_b),
        "r_beta_vs_lnW": _corr([math.log(r["width"]) for r in valid_b], [r["beta_pn2"] for r in valid_b]),
        "r_beta_vs_dom_mode": _corr([r["dominant_mode_frac"] for r in valid_b], [r["beta_pn2"] for r in valid_b]),
        "r_beta_vs_entropy": _corr([r["entropy_nats"] for r in valid_b], [r["beta_pn2"] for r in valid_b]),
        "r_beta_vs_ntk_cos": _corr([r["ntk_cos_mean"] for r in valid_b], [r["beta_pn2"] for r in valid_b]),
        "relu_r_entropy_vs_ntk_cos": _corr([r["ntk_cos_mean"] for r in relu_cells], [r["entropy_nats"] for r in relu_cells]),
        "relu_r_dom_vs_lnW": _corr([math.log(r["width"]) for r in relu_cells], [r["dominant_mode_frac"] for r in relu_cells]),
        "relu_r_ntk_cos_vs_lnW": _corr([math.log(r["width"]) for r in relu_cells], [r["ntk_cos_mean"] for r in relu_cells]),
    }
    print("CORRELATIONS:", json.dumps(correlations, indent=2), flush=True)

    payload = {
        "round": "2027-01-02b",
        "elapsed_s": float(time.perf_counter() - t0),
        "cells": cells,
        "correlations": correlations,
    }
    save_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"Saved: {save_path.name} ({payload['elapsed_s']:.1f}s)", flush=True)
    return payload


if __name__ == "__main__":
    run_all(Path(__file__).resolve().parent / "results_u1_dynamical_sweep_jan02b.json")
