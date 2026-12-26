"""Five-bit transfer. Run predict and commit before run."""
from collections import defaultdict
from itertools import combinations, permutations, product
import json
import sys
import time

import numpy as np

from experiments.spike121303 import analyse, root, write

pred = root / "spike121304_predictions.json"
out = root / "spike121304.json"
bits = (np.arange(32)[:, None] >> np.arange(5)) & 1
x = 2 * bits - 1
powers = 1 << np.arange(32)


def dictionary():
    params = np.array(list(product(range(-2, 3), repeat=6)))
    z = params[:, :5] @ x.T + params[:, 5:]
    gates, mult = np.unique(np.r_[(z > 0) @ powers, (z >= 0) @ powers], return_counts=True)
    assert mult.sum() == 2 * 5**6 and np.array_equal(mult, mult[::-1])
    return gates[1:-1], mult[1:-1] + 1


def profile(t):
    return tuple(sum((t >> i) & 1 for i in range(1, 32) if i.bit_count() == k)
                 for k in range(1, 6))


def choose(g):
    rng = np.random.default_rng(121304)
    a, b = rng.choice(g, size=(2, 600000))
    ts = np.where(rng.integers(2, size=len(a)), a & b, a | b)
    pool = set(ts[(a != b) & (ts < 2**31)].tolist()) - set(g.tolist())
    ts = sorted(t for t in pool if not t % 2 and t+1 in pool)
    rng.shuffle(ts)
    perms = np.stack([bits[:, p] @ (1 << np.arange(5)) for p in permutations(range(5))])
    groups, used = defaultdict(list), set()
    for t in ts:
        if t in used:
            continue
        labels = ((np.array([t, t+1])[:, None] >> np.arange(32)) & 1)
        if not all(np.any(labels != labels[:, np.arange(32) ^ (1 << j)], axis=1).all()
                   for j in range(5)):
            continue
        used.update((labels[0][perms] @ powers).tolist())
        groups[profile(t)].append(t)
    pairs = [(a,b) for _, v in sorted(groups.items()) for a,b in zip(v[::2], v[1::2])]
    rng.shuffle(pairs)
    return pairs[:48], len(pairs)


def counts(g, tickets, queries):
    q = np.array(sorted(queries))
    count, mass = np.zeros((2, len(q)), dtype=np.int64)
    for start in range(0, len(g), 48):
        i = np.arange(start, min(len(g), start+48))
        a, b = np.nonzero(i[:, None] > np.arange(i[-1]))
        a = i[a]
        for t in (g[a] & g[b], g[a] | g[b]):
            j = np.searchsorted(q, t).clip(max=len(q)-1)
            ok = q[j] == t
            np.add.at(count, j[ok], 1)
            np.add.at(mass, j[ok], tickets[a[ok]] * tickets[b[ok]])
    assert (count > 0).all()
    return dict(zip(q.tolist(), zip(count.tolist(), mass.tolist())))


def predict():
    from scipy.optimize import linprog
    g, tickets = dictionary()
    pairs, available = choose(g)
    print(len(g), available, flush=True)
    queries = [k+h for pair in pairs for k in pair for h in (0, 1)]
    census = counts(g, tickets, queries) if queries else {}
    u = np.random.default_rng(15500).standard_normal((512, 6))
    u /= np.linalg.norm(u, axis=1, keepdims=True)
    z = np.c_[x, np.ones(32)] @ u.T

    def lp(phi, cost, t):
        y = 2 * ((t >> np.arange(32)) & 1) - 1
        design = y[:, None] * np.c_[phi, -phi, np.ones(32), -np.ones(32)]
        sol = linprog(np.r_[cost, cost, 0., 0.], A_ub=-design, b_ub=-np.ones(32),
                      method="highs")
        assert sol.success and (design @ sol.x).min() > 1-1e-6
        return float(sol.fun)

    scales = [1, 2, 4, 8]
    phi = np.concatenate([np.tanh(r*z) for r in scales], axis=1)
    rows = []
    for pair in pairs:
        assert profile(pair[0]) == profile(pair[1])
        for t in pair:
            (a,c),(b,d) = census[t], census[t+1]
            inc = sum(((t >> i) ^ (t >> j) ^ (t >> (i+j))) & 1
                      for i, j in combinations((1,2,4,8,16), 2)) / 10
            p = [lp(phi, np.repeat(scales, 512), t+h) for h in (0,1)]
            r = [lp(np.maximum(z,0), np.ones(512), t+h) for h in (0,1)]
            rows.append(dict(table=t, shells=profile(t), count=[a,b], mass=[c,d],
                             costs=p, relu_costs=r, C=b/(a+b), W=d/(c+d), I=inc,
                             P=float(1/(1+np.exp(p[1]-p[0]))),
                             R=float(1/(1+np.exp(r[1]-r[0])))))
    write(pred, dict(gates=len(g), available=available, tasks=rows))


def train(y, activation, optimizer):
    rng = np.random.default_rng(12130417)
    batch = len(y) * 32
    labels = np.repeat(y, 32, axis=0)[..., None]
    params = [rng.normal(size=(batch, 5, 8)) / np.sqrt(5), np.zeros((batch, 1, 8)),
              rng.normal(size=(batch, 8, 1)) / np.sqrt(8), np.zeros((batch, 1, 1))]
    first = [np.zeros_like(p) for p in params]
    second = [np.zeros_like(p) for p in params]
    w, bias, v, offset = params
    act = np.tanh if activation == "tanh" else lambda z: np.maximum(z, 0)
    for step in range(1, 601):
        h = act(x[1:] @ w + bias)
        err = -labels / (1 + np.exp(labels * (h @ v + offset))) / 31
        back = (err @ v.transpose(0,2,1)) * ((1-h*h) if activation == "tanh" else (h > 0))
        grads = (x[1:].T @ back, back.sum(1, keepdims=True),
                 h.transpose(0,2,1) @ err, err.sum(1, keepdims=True))
        for p, grad, m, s in zip(params, grads, first, second):
            if optimizer == "adam":
                m *= .9
                m += .1 * grad
                s *= .999
                s += .001 * grad**2
                p -= .03 * (m / (1 - .9**step)) / (np.sqrt(s / (1 - .999**step)) + 1e-8)
            else:
                s *= .99
                s += .01 * grad**2
                p -= .01 * grad / (np.sqrt(s) + 1e-8)
    logits = (act(x @ w + bias) @ v + offset).reshape(len(y), 32, 32)
    assert np.isfinite(logits).all()
    return logits


def run():
    report = {}
    for optimizer in ("adam", "rmsprop"):
        rows = json.loads(pred.read_text())["tasks"]
        tables = np.array([r["table"] for r in rows], dtype=int)
        y = 2 * ((tables[:, None] >> np.arange(1,32)) & 1) - 1
        joint = np.ones((len(rows),32), dtype=bool)
        for arm in ("tanh", "relu"):
            if not rows:
                break
            start = time.perf_counter()
            logits = train(y, arm, optimizer)
            fit = np.all(logits[:,:,1:] * y[:,None,:] > 0, axis=2)
            joint &= fit
            print(optimizer, arm, fit.sum(), round(time.perf_counter()-start,2), flush=True)
            for r, m, h in zip(rows, fit, logits[:,:,0]):
                r[arm] = dict(fit=m.tolist(), held=h.tolist())
        for r, m in zip(rows, joint):
            r.update(mask=m.tolist(), joint=int(m.sum()))
        d = analyse(rows, True)
        d.update(unfiltered=analyse(rows, False), joint=int(joint.sum()))
        d["verdicts"] = ["NO VERDICT" if d["eligible"] < 32 else
                         "HELD" if s >= bar else "BROKEN" if s <= 0 else "NEITHER"
                         for s, bar in zip(d["scores"], [.04,.01,.02,.005])]
        print(optimizer, d["eligible"], d["scores"], d["verdicts"], flush=True)
        report[optimizer] = dict(tasks=rows, **d)
    write(out, dict(**report, verdicts=sum([d["verdicts"] for d in report.values()], [])))


if __name__ == "__main__":
    {"predict": predict, "run": run}[sys.argv[1]]()
