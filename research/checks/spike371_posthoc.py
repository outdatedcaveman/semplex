"""Post hoc (not verdicts) for Spike 371: against P346's path-norm law, the seed ceiling, and a single global margin.
  python -m research.checks.spike371_posthoc
"""
import json
import numpy as np
from cerp import loglin
from experiments import spike354 as S354
from experiments.spike371 import LAM, PARTS, RAW, REF, ROOT, SEEDS, K, direct, margins, pr, tasks

R = np.zeros((2, len(LAM), 200, 16))
for rep in (0, 1):
    for p in range(PARTS):
        z = np.load(RAW / f"smc_{rep}_{p}.npz"); R[rep][:, z["ts"]] = z["cnt"]
P = np.concatenate([pr(direct()[0])[None], (pr(R[0]) + pr(R[1])) / 2]); lp = np.log((1000 * P + 1) / (1000 * P + 1).sum(2, keepdims=True))
A = np.load(RAW / "nets.npz"); F = A["F"].reshape(-1, SEEDS); fit = A["fit"].reshape(-1, SEEDS); TK = tasks(); m = margins(RAW / "nets.npz")
PN = {int(k): v for k, v in json.loads((ROOT / "experiments/results/spike217_raw/pn.json").read_text()).items()}
rows = []
for r in S354.rows_for(8):
    t = r["task"]; held = [x for x in range(K) if not (TK[t][1] >> x) & 1]; g = np.array([c["g"] for c in r["comps"]])
    ix = np.array([sum(((int(h) >> x) & 1) << a for a, x in enumerate(held)) for h in g]); c = lambda s: np.array([((F[t, s] == h) & fit[t, s]).sum() for h in g], float)
    pn = np.array([np.nan if PN[int(h)] is None else PN[int(h)] for h in g]); pn[np.isnan(pn)] = np.nanmax(pn) + 1
    rows.append(dict(t=t, ref=c(slice(0, REF)), ev=c(slice(REF, SEEDS)), L=lp[:, t][:, ix], pn=pn, nv=np.array([q["nv"] for q in r["comps"]], float),
                     bits=np.array([[(int(h) >> x) & 1 for x in held] for h in g])))
N = sum(r["ev"].sum() for r in rows); lsm = lambda s: s - np.log(np.exp(s - s.max()).sum()) - s.max()
def held(feat):
    G = [[(r["ev"], feat(r)) for r in rows if r["t"] % 2 == e] for e in (0, 1)]; k = G[0][0][1].shape[1]; th = [np.asarray(loglin.fit(G[1 - e], k)[0]) for e in (0, 1)]
    return float(np.mean([sum(w @ lsm(X @ th[e]) for w, X in G[e]) / sum(w.sum() for w, _ in G[e]) for e in (0, 1)])), [t.tolist() for t in th]
def agree(q):
    s = 0
    for r in rows:
        p = np.exp(q(r)); maj = (p @ r["bits"] / p.sum() > 0.5).astype(int); s += r["ev"] @ (r["bits"] == maj).mean(1)
    return float(s / N)
c = lambda *f: (lambda r: np.stack([g(r) for g in f], 1)); fpn = lambda r: -r["pn"]; fm = lambda r: r["L"][4]; fnv = lambda r: -r["nv"]; f0 = lambda r: r["L"][0]
seed = lambda r: np.log((r["ref"] + 0.5) / (r["ref"] + 0.5).sum()); out = {"ll": {}, "agree": {}, "theta": {}}
out["ll"]["margin prior, 0 fitted"] = float(sum(r["ev"] @ fm(r) for r in rows) / N); out["ll"]["other 20 seeds of the same task (ceiling)"] = float(sum(r["ev"] @ seed(r) for r in rows) / N)
for nm, f in {"path norm, 1 fitted (P346)": c(fpn), "path norm + nv": c(fpn, fnv), "prior + path norm": c(f0, fpn), "margin prior + path norm": c(fm, fpn), "margin prior tempered": c(fm)}.items():
    out["ll"][nm], out["theta"][nm] = held(f)
b = float(loglin.fit([(r["ev"], c(fpn)(r)) for r in rows], 1)[0][0])
out["agree"] = {"margin prior": agree(fm), "path norm": agree(lambda r: -b * r["pn"]), "plain prior": agree(f0), "ceiling": agree(seed)}
d = np.array([r["ev"] @ (fm(r) - lsm(-b * r["pn"])) for r in rows]); w = np.array([r["ev"].sum() for r in rows]); rng = np.random.default_rng(0)
out["margin prior minus path norm (beta fitted on these nets), ci95"] = [float(d.sum() / N), *np.percentile([d[k].sum() / w[k].sum() for k in (rng.integers(0, 200, 200) for _ in range(2000))], [2.5, 97.5]).tolist()]
cor = [np.corrcoef(r["L"][4], -r["pn"])[0, 1] for r in rows]; out["median within-task corr(log margin prior, -path norm)"] = float(np.median(cor))
print(json.dumps(out, indent=1)); (ROOT / "research/checks/spike371_posthoc.json").write_text(json.dumps(out, indent=1))
# beta implied by the margin-conditioned prior: fit exp(-beta PN) (and + nv) to its own probabilities, no trained net used
imp = {}
for j, l in enumerate((0.0, *LAM)):
    G = lambda f: [(np.exp(r["L"][j]), f(r)) for r in rows]
    imp[str(l)] = {"beta_PN": float(loglin.fit(G(c(fpn)), 1)[0][0]), "PN+nv": [float(x) for x in loglin.fit(G(c(fpn, fnv)), 2)[0]], "nv alone": float(loglin.fit(G(c(fnv)), 1)[0][0])}
G = lambda f: [(r["ev"], f(r)) for r in rows]
imp["trained nets"] = {"beta_PN": b, "PN+nv": [float(x) for x in loglin.fit(G(c(fpn, fnv)), 2)[0]], "nv alone": float(loglin.fit(G(c(fnv)), 1)[0][0])}
bs = []
for _ in range(300):
    k = rng.integers(0, 200, 200); bs.append(float(loglin.fit([(rows[i]["ev"], c(fpn)(rows[i])) for i in k], 1)[0][0]))
imp["trained nets"]["beta_PN_ci95"] = np.percentile(bs, [2.5, 97.5]).tolist()
out["implied"] = imp; print(json.dumps(imp, indent=1)); (ROOT / "research/checks/spike371_posthoc.json").write_text(json.dumps(out, indent=1))
