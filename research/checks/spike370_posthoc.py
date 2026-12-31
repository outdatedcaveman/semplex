"""Post hoc (not a verdict): does conditioning on ANY attainable margin help?  Same-sample-size comparison.
Tasks with >= 100 surviving random nets at that lambda; the prior is subsampled to the same number of nets.
  python -m research.checks.spike370_posthoc
"""
import json
import numpy as np
from experiments import spike354 as S354
from experiments.spike370 import LAM, PARTS, RAW, REF, SEEDS, K, ROOT, tasks

cnt = sum(np.load(RAW / f"counts_{p}.npy") for p in range(PARTS)); D = np.load(RAW / "nets.npz"); TK = tasks(); rng = np.random.default_rng(0)
F = D["F"].reshape(-1, SEEDS)[:, REF:]; fit = D["fit"].reshape(-1, SEEDS)[:, REF:]
NN = np.zeros((len(TK), 16)); NV = np.zeros((len(TK), 16))
for r in S354.rows_for(8):
    t = r["task"]; held = [x for x in range(K) if not (TK[t][1] >> x) & 1]
    for c in r["comps"]:
        i = sum(((c["g"] >> x) & 1) << a for a, x in enumerate(held)); NN[t, i] = ((F[t] == c["g"]) & fit[t]).sum(); NV[t, i] = c["nv"]
lp = lambda c: np.log((c + 1) / (c + 1).sum(-1, keepdims=True)); out = {}
for q, nm in ((0, "pn"), (1, "l2")):
    for j in (1, 2):
        c = cnt[q, j]; ok = c.sum(1) >= 100
        if ok.sum() < 10: continue
        p0 = cnt[q, 0][ok] / cnt[q, 0][ok].sum(1, keepdims=True); n = c[ok].sum(1); w = NN[ok]
        sub = np.mean([(w * lp(np.array([rng.multinomial(a, b) for a, b in zip(n, p0)]))).sum(1) for _ in range(50)], 0)
        d = (w * lp(c[ok])).sum(1) - sub; W = w.sum(1)
        bs = [d[k].sum() / W[k].sum() for k in (rng.integers(0, len(d), len(d)) for _ in range(2000))]
        nv = lambda P: float((P * NV[ok]).sum(1).mean())
        out[f"{nm} lambda={LAM[j]}"] = {"tasks": int(ok.sum()), "ll_conditioned_minus_prior": float(d.sum() / W.sum()), "ci95": np.percentile(bs, [2.5, 97.5]).round(3).tolist(),
            "mean_nv_prior": nv(p0), "mean_nv_conditioned": nv(c[ok] / n[:, None]), "mean_nv_trained": nv(w / W[:, None])}
print(json.dumps(out, indent=1)); (ROOT / "research/checks/spike370_posthoc.json").write_text(json.dumps(out, indent=1))
