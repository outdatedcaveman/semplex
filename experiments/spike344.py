"""Spike 344: the razor law for two needed units (XOR in [2,1] threshold networks), p = 1.

Real-weight no-compensation (Theorem 12's argument holds for any shifts): a [2,1] network computes XOR on every inert
slice iff its output gate g is an AND/OR of literals and its two units keep the matching 2-input tables on every slice,
independently.  Hence, exactly,
    P_net(u) = sum_g P(g) * sum_{(T1,T2): g(T1,T2) = XOR} P_T1(u) P_T2(u),
with P_T(u) the single-unit probability (experiments/razorquad3.py): P_AND = P_NAND, P_OR = P_NOR, and the four
one-point tables and their complements all equal P_ONEPT (unit negation, input swap).  Prior: active parameters and
output parameters i.i.d. from the prior under test; inert weights Laplace(0,1).
usage: python -m experiments.spike344 check | run | analyse
"""
import json, math, sys, itertools
from pathlib import Path
import numpy as np
from experiments import razorquad as rq, razorquad3 as r3
from experiments.spike336 import GTable

RES = Path(__file__).resolve().parent / "results" / "spike344.json"
US = [32, 64, 128, 256]; TABLES = ["AND", "OR", "ONEPT"]
PRIORS = {"uniform": "uniform", "gennorm4": ("gennorm", 4.0, 1.0), "gauss": ("gennorm", 2.0, 0.5),
          "laplace": ("gennorm", 1.0, 1.0)}
XS = [(0, 0), (1, 0), (0, 1), (1, 1)]
XOR = sum(1 << k for k, (a, b) in enumerate(XS) if a ^ b)
CLASS = {0b1000: "AND", 0b0111: "AND", 0b1110: "OR", 0b0001: "OR",
         0b0010: "ONEPT", 0b0100: "ONEPT", 0b1101: "ONEPT", 0b1011: "ONEPT"}


def gate_code(v1, v2, t0):
    """table of g(h1, h2) = [v1 h1 + v2 h2 + t0 >= 0] over (h1, h2) = 00, 10, 01, 11."""
    c = np.zeros(np.shape(v1), dtype=np.int64)
    for k, (h1, h2) in enumerate(XS):
        c |= ((v1 * h1 + v2 * h2 + t0) >= 0).astype(np.int64) << k
    return c


def pair_sum(g, P):
    """sum over AND-family tables (T1, T2) with g(T1(x), T2(x)) = XOR(x) of P_T1 P_T2."""
    s = 0.0
    for T1, T2 in itertools.product(CLASS, CLASS):
        out = 0
        for k in range(4):
            h1, h2 = T1 >> k & 1, T2 >> k & 1
            out |= (g >> (h1 + 2 * h2) & 1) << k
        if out == XOR:
            s += P[CLASS[T1]] * P[CLASS[T2]]
    return s


def gate_probs(spec, n, rng):
    v1, v2, t0 = (rq.sample_prior(spec, n, rng) for _ in range(3))
    codes, counts = np.unique(gate_code(v1, v2, t0), return_counts=True)
    return {int(c): k / n for c, k in zip(codes, counts)}


def formula(spec, u, logP, pg):
    P = {T: math.exp(logP[T]) for T in TABLES}
    return sum(p * pair_sum(g, P) for g, p in pg.items())


def log_formula(logP, pg):
    m = max(logP.values()) * 2
    P = {T: math.exp(logP[T] - m / 2) for T in TABLES}
    return math.log(sum(p * pair_sum(g, P) for g, p in pg.items())) + m


def mc_net(spec, u, n, rng):
    hits = 0
    for _ in range(n // 100000):
        m = 100000
        A = [[rq.sample_prior(spec, m, rng) for _ in range(3)] for _ in range(2)]
        V = [rng.laplace(0, 1, (m, u)) for _ in range(2)]
        v1, v2, t0 = (rq.sample_prior(spec, m, rng) for _ in range(3))
        ok = np.ones(m, bool)
        for y in itertools.product((0, 1), repeat=u):
            y = np.array(y, float)
            sh = [V[j] @ y if u else np.zeros(m) for j in range(2)]
            for (x1, x2) in XS:
                h = [(A[j][0] * x1 + A[j][1] * x2 + A[j][2] + sh[j]) >= 0 for j in range(2)]
                ok &= ((v1 * h[0] + v2 * h[1] + t0) >= 0) == bool(x1 ^ x2)
        hits += int(ok.sum())
    pr = hits / n
    return pr, math.sqrt(max(pr * (1 - pr), 1e-300) / n)


def check():
    rng = np.random.default_rng(344); out = {}
    spec = PRIORS["gauss"]
    pg = gate_probs(spec, 4_000_000, rng)
    out["gate_probs_gauss"] = pg
    for u in [0, 1, 2, 3]:
        gt = GTable(max(u, 1)) if u else None
        logP = {}
        for T in TABLES:
            if u == 0:
                logP[T] = math.log(r3.mc_table(spec, T, 0, 4_000_000, rng)[0])  # u = 0: no inert weights
            else:
                logP[T] = r3.log_P_table(spec, T, u, gt)
        f = formula(spec, u, logP, pg); pm, se = mc_net(spec, u, 20_000_000, rng)
        out[f"u{u}"] = {"formula": f, "mc_net": pm, "se": se, "z": (f - pm) / se}
    g = GTable(256)
    for T in TABLES:
        a = r3.log_P_table(spec, T, 256, g); b = r3.log_P_table(spec, T, 256, g, ntau=320, neta=96, nt=3600)
        out[f"refine_diff_u256_{T}"] = a - b
    print(json.dumps(out, indent=1))


def run():
    rng = np.random.default_rng(3440)
    res = {"US": US, "logP": {}, "pg": {}}
    for name, spec in PRIORS.items():
        res["pg"][name] = {str(k): v for k, v in gate_probs(spec, 4_000_000, rng).items()}
    for u in US:
        g = GTable(u)
        for name, spec in PRIORS.items():
            for T in TABLES:
                res["logP"].setdefault(f"{name}_{T}", {})[str(u)] = r3.log_P_table(spec, T, u, g)
                print(u, name, T, res["logP"][f"{name}_{T}"][str(u)], flush=True)
    RES.write_text(json.dumps(res, indent=1))


def analyse():
    res = json.loads(RES.read_text()); lp = res["logP"]
    pred = {"uniform": 1.0, "gennorm4": 0.75, "gauss": 0.5, "laplace": 0.0}
    Lxor, cT, cX = {}, {}, {}
    for name in PRIORS:
        pg = {int(k): v for k, v in res["pg"][name].items()}
        Lxor[name] = {u: -log_formula({T: lp[f"{name}_{T}"][str(u)] for T in TABLES}, pg) for u in US}
        cX[name] = rq.c_fit(US, [Lxor[name][u] for u in US])
        for T in TABLES:
            cT[f"{name}_{T}"] = rq.c_fit(US, [-lp[f"{name}_{T}"][str(u)] for u in US])
    v = {"H344.2": abs(cX["uniform"] - 2.0) <= 0.05, "H344.3": abs(cX["gennorm4"] - 1.5) <= 0.05,
         "H344.4": abs(cX["gauss"] - 1.0) <= 0.05, "H344.5": abs(cX["laplace"]) <= 0.05,
         "H344.6": all(abs(cT[f"{n}_{T}"] - pred[n]) <= 0.03 for n in PRIORS for T in TABLES)}
    v = {k: ("HELD" if x else "BROKEN") for k, x in v.items()}
    res.update(verdicts=v, c_xor=cX, c_table=cT, L_xor={n: {str(u): x for u, x in d.items()} for n, d in Lxor.items()})
    RES.write_text(json.dumps(res, indent=1))
    print(json.dumps({k: res[k] for k in ["verdicts", "c_xor", "c_table"]}, indent=1))


if __name__ == "__main__":
    {"check": check, "run": run, "analyse": analyse}[sys.argv[1]]()
