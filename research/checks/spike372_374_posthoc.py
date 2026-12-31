"""Post hoc checks on Spikes 372-374 (no verdicts).  python -m research.checks.spike372_374_posthoc
(a) n = 6: implied beta from raw sampler counts instead of add-one smoothed probabilities; dependence on smoothing.
(b) n = 4: the same correction at every k.   (c) Spike 373: correlations within each optimizer."""
import json
import numpy as np
from experiments import msmc as S
from experiments.spike218 import tasks, RAW as R218

out = {}
def fit(W, pn): return S.beta_fit(W, -pn)[0]
# (a)
c = np.zeros((2, 3, 100, 64)); R = S.RES / "spike374_raw"
for q in range(4):
    z = np.load(R / f"smc_{q}.npz"); c[:, :, z["ts"]] = z["cnt"]
P = {}
for f in R218.glob("pn_*.json"): P.update({int(k): v for k, v in json.loads(f.read_text()).items()})
raw = np.array([[np.nan if P.get(g) is None else P[g] for g in r] for r in S.comps(6, tasks())])
pn = np.where(np.isnan(raw), np.nanmax(raw, 1, keepdims=True) + 1, raw)
z = np.load(R / "nets.npz"); W = S.counts(z["ix"], z["fit"], 20, slice(10, 20), 64)
p = (c / c.sum(3, keepdims=True)).mean(0); ll = lambda q: float((W * q).sum() / W.sum())
bm = fit(W, pn); r = np.random.default_rng(0)
bb = [fit(W[k], pn[k]) for k in (r.integers(0, 100, 100) for _ in range(300))]
out["n6"] = dict(nan_share=float(np.isnan(raw).mean()), runs_on_nan=float((W * np.isnan(raw)).sum() / W.sum()), beta_measured=bm, beta_measured_ci=np.percentile(bb, [2.5, 97.5]).tolist(),
    implied_raw=[fit(p[l], pn) for l in range(3)], implied_smoothed=[fit(np.exp(S.smooth(p[l])), pn) for l in range(3)],
    implied_raw_by_replicate=[fit(c[j, 2] / c[j, 2].sum(1, keepdims=True), pn) for j in (0, 1)],
    measured_after_same_smoothing=fit(np.exp(S.lsm(np.log(np.exp(S.lsm(-bm * pn)) * 1000 + 1))), pn),
    ll_by_smoothing={str(t): [ll(S.smooth(p[l], t)) for l in range(3)] for t in (100., 300., 1000., 3000., 10000.)},
    runs_on_zero_count=[float((W * (p[l] == 0)).sum() / W.sum()) for l in range(3)],
    ll_beta=[ll(S.lsm(-b * pn)) for b in (2., 2.5, 3.2557, 4.)])
mix = {}
for a in (0, .25, .5, .75, 1): mix[str(a)] = ll(S.lsm(a * S.smooth(p[2]) + (1 - a) * -3.2557 * pn))
out["n6"]["mix_margin_weight"] = mix
out["n6"]["path_norm_modal"] = float((W[np.arange(100), pn.argmin(1)]).sum() / W.sum())
out["n6"]["mass_on_min_pn"] = dict(nets=float((W[np.arange(100), pn.argmin(1)]).sum() / W.sum()), prior=[float(p[l][np.arange(100), pn.argmin(1)].mean()) for l in range(3)], law=float(np.exp(S.lsm(-3.2557 * pn))[np.arange(100), pn.argmin(1)].mean()))
P6, W6, PN6 = p, W, pn
# (c)
d = json.load(open(S.RES / "spike373.json"))["cells"]
g = {}
for o in ("gd", "adam", "adamw"):
    x = [d[f"{o}_{t}"] for t in (400, 1600, 6400, 25600)]
    g[o] = dict(margin=[a["margin"] for a in x], implied=[a["beta_implied"] for a in x], measured=[a["beta_measured"] for a in x], r=float(np.corrcoef([a["beta_implied"] for a in x], [a["beta_measured"] for a in x])[0, 1]))
out["within_optimizer"] = g
out["ratio_range"] = [min(a["beta_implied"] / a["beta_measured"] for a in d.values()), max(a["beta_implied"] / a["beta_measured"] for a in d.values())]
# (b) raw-count implied beta at n = 4: Spike 372 (every k) and Spike 373 (every cell), with task-bootstrap intervals
from experiments import spike372 as A, spike373 as B
def ci(f, T, n=200):
    r = np.random.default_rng(0); return np.percentile([f(r.integers(0, T, T)) for _ in range(n)], [2.5, 97.5]).tolist()
PN = S.pn4(); out["n4"] = {}
for k in A.KS:
    z = np.load(A.RAW / f"k{k}.npz"); _, TK = A.load(k); c = z["cnt"]; p = (c / c.sum(3, keepdims=True)).mean(0)
    pn = np.array([PN[g] for g in S.comps(4, TK)]); W = S.counts(z["ix"], z["fit"], 40, slice(20, 40), 16); bm, bi = fit(W, pn), fit(p[2], pn)
    out["n4"][k] = dict(measured=bm, implied_raw=bi, ratio=bi / bm, ratio_ci=ci(lambda i: fit(p[2][i], pn[i]) / fit(W[i], pn[i]), 200))
m = B.med(); c = np.zeros((2, 11, 200, 16))
for q in range(4):
    z = np.load(B.RAW / f"smc_{q}.npz"); c[:, :, z["ts"]] = z["cnt"]
p = (c / c.sum(3, keepdims=True)).mean(0); mx = np.nanmax(m, (0, 1)); pn = np.array([PN[g] for g in S.comps(4, B.tasks())]); ar = np.arange(200); out["s373_raw"] = {}
def cell(a, b):
    u = np.clip(m[a, b] / mx, 0, 1) * 10; i = np.minimum(u.astype(int), 9); f = (u - i)[:, None]; P = (1 - f) * p[i, ar] + f * p[i + 1, ar]
    z = np.load(B.RAW / f"nets_{B.OPTS[a]}.npz"); W = S.counts(z["ix"][b], z["fit"][b], 20, slice(10, 20), 16); return P, W
for a, o in enumerate(B.OPTS):
    D = [cell(a, b) for b in range(4)]
    out["s373_raw"][o] = dict(implied=[fit(P, pn) for P, _ in D], measured=[fit(W, pn) for _, W in D],
        change_measured_ci=ci(lambda i: fit(D[3][1][i], pn[i]) - fit(D[0][1][i], pn[i]), 200), change_implied_ci=ci(lambda i: fit(D[3][0][i], pn[i]) - fit(D[0][0][i], pn[i]), 200))
x = [b for o in B.OPTS for b in out["s373_raw"][o]["implied"]]; y = [b for o in B.OPTS for b in out["s373_raw"][o]["measured"]]
out["s373_raw"]["pearson"] = float(np.corrcoef(x, y)[0, 1]); out["s373_raw"]["ratios"] = [float(u / v) for u, v in zip(x, y)]
# (d) n = 6: half against full margin, and the mixture weight chosen on the other half of the tasks
L = [S.smooth(p6) for p6 in P6]; per = lambda q: (W6 * q).sum(1)
out["n6"]["half_minus_full_ci"] = S.boot(per(L[1] - L[2]), W6.sum(1))
grid = np.linspace(0, 1, 21); cv = 0.0
for te in (0, 1):
    tr = np.arange(100) % 2 != te; g = [S.lsm(w * L[2] - (1 - w) * 3.2557 * PN6) for w in grid]; best = g[int(np.argmax([per(q)[tr].sum() for q in g]))]; cv += per(best)[~tr].sum()
out["n6"]["mix_cross_validated"] = float(cv / W6.sum())
print(json.dumps(out, indent=1)); (S.ROOT / "research/checks/spike372_374_posthoc.json").write_text(json.dumps(out, indent=1))
