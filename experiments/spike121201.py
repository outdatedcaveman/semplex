"""Tied two-gate completions. See SPIKE_121201_REPORT.md for the frozen test."""
from fractions import Fraction
from itertools import combinations
import json
from math import erf, sqrt
from pathlib import Path

import numpy as np

from cerp.atlas import ltfs


def census(gates):
    counts = np.zeros(65536, dtype=np.int64)
    for left, right in combinations(gates, 2):
        counts[left & right] += 1
        counts[left | right] += 1
    return counts


def tasks():
    tables, _ = ltfs(4)
    thresholds = sorted(tables)
    assert len(thresholds) == 1882 and thresholds[0] == 0 and thresholds[-1] == 65535
    gates = thresholds[1:-1]
    counts = census(gates)
    assert np.array_equal(counts, census(reversed(gates)))
    assert counts.sum() == len(gates) * (len(gates) - 1)
    counts[thresholds] = 0
    assert np.array_equal(counts, counts[::-1])
    rows = []
    for table in range(0, 32768, 2):
        a, b = map(int, counts[table:table + 2])
        if min(a, b):
            rows.append((-Fraction(max(a, b), min(a, b)), table, a, b))
    return sorted(rows)


def train(x, target, seed):
    rng = np.random.default_rng(seed)
    batch = len(target) * 32
    y = np.repeat(target, 32, axis=0)[..., None]
    params = [rng.normal(size=(batch, 4, 8)) / 2, np.zeros((batch, 1, 8)),
              rng.normal(size=(batch, 8, 1)) / sqrt(8), np.zeros((batch, 1, 1))]
    first = [np.zeros_like(w) for w in params]
    second = [np.zeros_like(w) for w in params]
    w, bias, v, offset = params
    for step in range(1, 601):
        hidden = np.tanh(x[1:] @ w + bias)
        logits = hidden @ v + offset
        error = -y / (1 + np.exp(y * logits)) / 15
        back = (error @ v.transpose(0, 2, 1)) * (1 - hidden**2)
        grads = (x[1:].T @ back, back.sum(1, keepdims=True),
                 hidden.transpose(0, 2, 1) @ error, error.sum(1, keepdims=True))
        for param, grad, m, s in zip(params, grads, first, second):
            m *= .9
            m += .1 * grad
            s *= .999
            s += .001 * grad**2
            param -= .03 * (m / (1 - .9**step)) / (np.sqrt(s / (1 - .999**step)) + 1e-8)
    out = (np.tanh(x @ w + bias) @ v + offset).reshape(len(target), 32, 16)
    assert np.isfinite(out).all()
    return out


def run(pool, seed, min_tasks):
    x = 2 * ((np.arange(16)[:, None] >> np.arange(4)) & 1) - 1
    y = np.array([[2 * ((table >> i) & 1) - 1 for i in range(1, 16)]
                  for _, table, _, _ in pool])
    kernel = np.exp(-(x[:, None] != x).sum(-1).astype(float))
    coeff = np.linalg.solve(kernel[1:, 1:] + .01 * np.eye(15), kernel[1:, 0])
    sd = sqrt(1 - kernel[0, 1:] @ coeff)
    out = train(x, y, seed)
    rows = []
    for i, (_, table, a, b) in enumerate(pool):
        fit = np.all(out[i, :, 1:] * y[i] > 0, axis=1)
        hits = int((out[i, fit, 0] > 0).sum())
        n = int(fit.sum())
        gp = .5 * (1 + erf((y[i] @ coeff) / (sqrt(2) * sd)))
        p = np.array([b / (a+b), .5, gp])
        score = (hits * np.log(p) + (n-hits) * np.log1p(-p)) / n if n else None
        rows.append(dict(table=table, counts=[a, b], fit=n, ones=hits,
                         probabilities=p.tolist(), scores=None if n == 0 else score.tolist(),
                         logits=out[i, :, 0].tolist(), fit_mask=fit.tolist()))
    kept = [r["scores"] for r in rows if r["fit"] >= 16]
    scores = np.mean(kept, axis=0).tolist() if kept else None
    diffs = [scores[0] - s for s in scores[1:]] if kept else []
    verdicts = ["HELD" if d >= .02 else "BROKEN" if d <= 0 else "NEITHER" for d in diffs]
    if len(kept) < min_tasks:
        verdicts = ["NO VERDICT"] * 2
    result = dict(eligible=len(kept), scores=scores, differences=diffs, verdicts=verdicts)
    return dict(result, tasks=rows)


def save(result, spike):
    print({k:v for k,v in result.items() if k != "tasks"})
    Path(__file__).with_name("results").joinpath(f"spike{spike}.json").write_text(
        json.dumps(result, indent=1, allow_nan=False) + "\n", encoding="utf8")


if __name__ == "__main__":
    selected = tasks()[:48]
    assert len(selected) == 48
    save(run(selected, 121201, 40), 121201)
