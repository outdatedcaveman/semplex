"""Spike 121302. Run predict and commit its JSON before run."""
from collections import defaultdict
from itertools import combinations, product
import json
import sys
from math import sqrt
from pathlib import Path

import numpy as np

from cerp.atlas import ltfs
from experiments import spike121201 as old
from experiments.spike121204 import orbit

root = Path(__file__).with_name("results")
pred = root / "spike121302_predictions.json"
out = root / "spike121302.json"
x = 2 * ((np.arange(16)[:, None] >> np.arange(4)) & 1) - 1


def write(path, data):
    with path.open("x", encoding="utf8", newline="\n") as f:
        f.write(json.dumps(data, indent=1, allow_nan=False) + "\n")


def profile(t):
    return tuple(sum((t >> i) & 1 for i in range(1, 16) if i.bit_count() == d)
                 for d in range(1, 5))


def select(count):
    used = set()
    for spike in (121201, 121203, 121204):
        for r in json.loads((root / f"spike{spike}.json").read_text())["tasks"]:
            used.update(orbit(r["table"]))
    groups = defaultdict(list)
    for t in range(0, 32768, 2):
        if t not in used and min(count[t:t+2]) > 0:
            groups[profile(t)].append(t)
            used.update(orbit(t))
    rng = np.random.default_rng(121301)
    pairs = []
    for _, ts in sorted(groups.items()):
        rng.shuffle(ts)
        pairs.extend(zip(ts[::2], ts[1::2]))
    rng.shuffle(pairs)
    return pairs[64:], len(pairs)


def census():
    gates = np.array(sorted(ltfs(4)[0]), dtype=np.int64)
    assert len(gates) == 1882
    g = gates[1:-1]
    params = np.array(list(product(range(-3, 4), repeat=5)))
    z = params[:, :4] @ x.T + params[:, 4:]
    powers = 1 << np.arange(16)
    raw = np.bincount(np.r_[(z > 0) @ powers, (z >= 0) @ powers], minlength=65536)
    assert raw.sum() == 2 * 7**5 and raw[gates].sum() == raw.sum()
    tickets = 1 + raw[g]
    weighted = np.zeros(65536, dtype=np.int64)
    count = np.zeros_like(weighted)
    for j, a in enumerate(g):
        for output in (g[:j] & a, g[:j] | a):
            np.add.at(weighted, output, tickets[:j] * tickets[j])
            np.add.at(count, output, 1)
    assert weighted.sum() == tickets.sum()**2 - tickets @ tickets
    for arr in (weighted, count):
        assert np.array_equal(arr, arr[::-1])
        arr[gates] = 0
    return count, weighted


def predict():
    from scipy.optimize import linprog
    K = 16
    # Spike 155 functions inlined to avoid importing the unrelated SAT backend.
    SCALES = (1.0, 2.0, 4.0, 8.0)


    def dictionary(ndir=4000):
        rng = np.random.default_rng(15_500); U = rng.standard_normal((ndir, 5)); U /= np.linalg.norm(U, axis=1, keepdims=True)
        XA = np.c_[x, np.ones(K)]
        Phi = np.concatenate([np.tanh(r * (XA @ U.T)) for r in SCALES], 1)   # (16, 4*ndir)
        cost = np.concatenate([np.full(ndir, r) for r in SCALES])
        return Phi, cost


    def lp_predict(f, c, Phi, cost):
        seen = [x for x in range(K) if (c >> x) & 1]; y = np.array([2 * ((f >> x) & 1) - 1 for x in seen], float)
        P = Phi[seen]; m = P.shape[1]
        # variables: a+ (m), a- (m), beta+ , beta-
        obj = np.concatenate([cost, cost, [0.0, 0.0]])
        A = -np.c_[y[:, None] * P, -y[:, None] * P, y, -y]
        res = linprog(obj, A_ub=A, b_ub=-np.ones(len(seen)), bounds=(0, None), method="highs")
        if res.status != 0:
            return None, None
        a = res.x[:m] - res.x[m:2 * m]; beta = res.x[2 * m] - res.x[2 * m + 1]
        return Phi @ a + beta, float(res.fun)


    count, weighted = census()
    pairs, available = select(count)
    phi, cost = dictionary(512)
    rows = []
    for pair in pairs:
        assert profile(pair[0]) == profile(pair[1])
        for t in pair:
            a, b = count[t:t+2].tolist()
            c, d = weighted[t:t+2].tolist()
            inc = sum(((t >> i) ^ (t >> j) ^ (t >> (i+j))) & 1
                      for i, j in combinations((1, 2, 4, 8), 2)) / 6
            costs = [lp_predict(t+h, 65535, phi, cost)[1] for h in (0, 1)]
            p = 1 / (1 + np.exp(costs[1]-costs[0]))
            rows.append(dict(table=t, shells=profile(t), count=[a, b], mass=[c, d],
                             costs=costs, C=b/(a+b), W=d/(c+d), I=inc, P=p))
    reserved = json.loads((root / "spike121301_predictions.json").read_text())
    seen = {k for r in reserved["tasks"] for k in orbit(r["table"])}
    assert not any(r["table"] in seen for r in rows)
    assert len(rows) == (available - 64)*2
    write(pred, dict(available=available, tasks=rows))
    print(available, len(rows)//2, flush=True)


# Reuse the Spike 121201 update with ReLU and its derivative.
def relu(x, target, seed):
    rng = np.random.default_rng(seed)
    batch = len(target) * 32
    y = np.repeat(target, 32, axis=0)[..., None]
    params = [rng.normal(size=(batch, 4, 8)) / 2, np.zeros((batch, 1, 8)),
              rng.normal(size=(batch, 8, 1)) / sqrt(8), np.zeros((batch, 1, 1))]
    first = [np.zeros_like(w) for w in params]
    second = [np.zeros_like(w) for w in params]
    w, bias, v, offset = params
    for step in range(1, 601):
        hidden = np.maximum(x[1:] @ w + bias, 0)
        logits = hidden @ v + offset
        error = -y / (1 + np.exp(y * logits)) / 15
        back = (error @ v.transpose(0, 2, 1)) * (hidden > 0)
        grads = (x[1:].T @ back, back.sum(1, keepdims=True),
                 hidden.transpose(0, 2, 1) @ error, error.sum(1, keepdims=True))
        for param, grad, m, s in zip(params, grads, first, second):
            m *= .9
            m += .1 * grad
            s *= .999
            s += .001 * grad**2
            param -= .03 * (m / (1 - .9**step)) / (np.sqrt(s / (1 - .999**step)) + 1e-8)
    out = (np.maximum(x @ w + bias, 0) @ v + offset).reshape(len(target), 32, 16)
    assert np.isfinite(out).all()
    return out


def run():
    data = json.loads(pred.read_text())
    rows = data["tasks"]
    tables = np.array([r["table"] for r in rows], dtype=int)
    y = 2 * ((tables[:, None] >> np.arange(1, 16)) & 1) - 1
    for name, fn, seed in (("tanh", old.train, 121304), ("relu", relu, 121305)):
        if not rows:
            break
        logits = fn(x, y, seed)
        fit = np.all(logits[:, :, 1:] * y[:, None, :] > 0, axis=2)
        for r, mask, held in zip(rows, fit, logits[:, :, 0]):
            r[name] = dict(fit=int(mask.sum()), ones=int((held[mask] > 0).sum()),
                           mask=mask.tolist(), held=held.tolist())
        print(name, fit.sum(), flush=True)
    data.update(analyse(rows))
    data["diagnostics"] = dict(scores=data.pop("scores"), verdicts=data.pop("verdicts"))
    scores = [None]*4
    if data["eligible"]:
        t, r = [data["summary"][name]["mae"] for name in ("tanh", "relu")]
        dt, dr = t["P"]-t["W"], r["P"]-r["W"]
        gain = min(t[k]+r[k] for k in t)/2 - (t["W"]+r["P"])/2
        scores = [dt-dr, dt, -dr, gain]
    data["scores"] = scores
    data["verdicts"] = ["NO VERDICT" if data["eligible"] < 32 else
                        "HELD" if s >= bar else "BROKEN" if s <= 0 else "NEITHER"
                        for s, bar in zip(scores, [.04, .01, .03, .005])]
    write(out, data)
    print(data["summary"], data["verdicts"])


def analyse(rows):
    trials = []
    arms = ("tanh", "relu")
    for a, b in zip(rows[::2], rows[1::2]):
        if min(r[n]["fit"] for n in arms for r in (a, b)) < 16:
            continue
        delta = {k: b[k]-a[k] for k in "CWIP"}
        delta.update(F=.5*np.sign(delta["C"]), Z=0)
        for n in arms:
            delta[n] = b[n]["ones"]/b[n]["fit"] - a[n]["ones"]/a[n]["fit"]
        trials.append(dict(pair=[a["table"], b["table"]], **delta))
    summary = {}
    if trials:
        for n in arms:
            m = {k: float(np.mean([abs(d[k]-d[n]) for d in trials])) for k in "CWIPFZ"}
            effect = float(np.mean([np.sign(d["C"])*d[n] for d in trials]))
            summary[n] = dict(mae=m, scores=[effect, m["F"]-m["C"], m["C"]-m["W"],
                                             min(m["P"], m["I"], m["Z"])-m["W"]])
    scores = np.minimum(*(summary[n]["scores"] for n in arms)).tolist() if trials else [None]*4
    return dict(eligible=len(trials), changes=trials, summary=summary, scores=scores,
                verdicts=["NO VERDICT" if len(trials) < 16 else "HELD" if s >= bar
                          else "BROKEN" if s <= 0 else "NEITHER"
                          for s, bar in zip(scores, [.05, .02, .01, .02])])


if __name__ == "__main__":
    {"predict": predict, "run": run}[sys.argv[1]]()
