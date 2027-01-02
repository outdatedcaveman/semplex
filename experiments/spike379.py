"""Spike 379 (pre-registered).  python -m experiments.spike379 run IDX (0..29) | analyse"""
import itertools, json, pathlib, sys
import numpy as np
from cerp import monoid as MO
from experiments import spike180 as S180, spike181 as S181, spike184 as S184
ROOT = pathlib.Path(__file__).resolve().parent.parent; RAW = ROOT / "experiments/results/spike379_raw"; OUT = ROOT / "experiments/results/spike379.json"
L, T0, STEPS, LAYERS, NG, LENS, GROUPS = 3, 30, 8000, 3, 10, (30, 60, 120, 240), ("in", "out_aperiodic", "out_periodic")   # letter 2 is neutral

def automata():
    """10 minimal Moore machines per group, 4 or 5 states (5 each), two real letters and a neutral one, binary output.  in: R-trivial."""
    rng = np.random.default_rng(37_900); out = {g: [] for g in GROUPS}; need = {(g, k): NG // 2 for g in GROUPS for k in (4, 5)}; seen = set()
    while any(need.values()):
        k = int(rng.integers(4, 6)); mono = rng.random() < .5; D = [[int(rng.integers(q if mono else 0, k)) for q in range(k)] for _ in range(2)] + [list(range(k))]; O = [int(v) for v in rng.integers(0, 2, k)]
        D, O, s = MO.minimise(D, O, 0)
        if len(O) != k or s != 0 or (str((D, O)) in seen): continue
        c = MO.classify(D); g = "in" if c["verdict"] == "IN" else None if c["verdict"] != "OUT" else "out_aperiodic" if c["aperiodic"] else "out_periodic"
        if g is None or not need[g, k]: continue
        seen.add(str((D, O))); need[g, k] -= 1; out[g].append(dict(group=g, D=D, O=O))
    return [a for g in GROUPS for a in out[g]]

def sample(A, B, T, rng):
    """Each string has its own rate of real letters, log-uniform on [1.5/T, 0.6], so longer tests hold both dilute and dense strings."""
    p = np.exp(rng.uniform(np.log(1.5 / T), np.log(.6), B)); X = np.where(rng.random((B, T)) < p[:, None], rng.integers(0, 2, (B, T)), 2); D = np.array(A["D"]); Q = np.zeros((B, T), int); q = np.zeros(B, int)
    for t in range(T): q = D[X[:, t], q]; Q[:, t] = q
    return X, Q, np.array(A["O"])[Q]

def build():
    import torch
    nn = torch.nn
    class M(nn.Module):
        """No positional encoding; a BOS token is prepended inside hidden()."""
        def __init__(s):
            super().__init__(); s.e = nn.Embedding(L + 1, 64); s.t = nn.TransformerEncoder(nn.TransformerEncoderLayer(64, 4, 256, dropout=0., batch_first=True, norm_first=True), LAYERS, enable_nested_tensor=False); s.n = nn.LayerNorm(64); s.h = nn.Linear(64, 1)
        def hidden(s, X):
            X = torch.cat([torch.full((len(X), 1), L), X], 1); n = X.shape[1]; return s.n(s.t(s.e(X), mask=torch.triu(torch.full((n, n), float("-inf")), 1), is_causal=True))[:, 1:]
        def forward(s, X): return s.h(s.hidden(X))
    return M()

def sba(ok, Q): return float(np.mean([ok[Q == q].mean() for q in np.unique(Q)]))

def blackbox(f):
    """Behavioural extraction from output queries only (L*-style observation table, all suffixes up to length 3, no equivalence queries)."""
    E = [e for r in range(4) for e in itertools.product(range(L), repeat=r)]
    def row(w):
        if not w: w_e = [e for e in E if e]; return (None,) + tuple(f([e for e in w_e]))
        return tuple(f([w + e for e in E]))
    S = [()]; R = {row(()): 0}; delta, out = {}, {0: 0}
    for i, w in enumerate(S):
        delta[i] = []
        for x in range(L):
            r = row(w + (x,))
            if r not in R:
                if len(S) >= 12: return None
                R[r] = len(S); S.append(w + (x,)); out[R[r]] = int(r[0])
            delta[i].append(R[r])
    return delta, out, 0

def run(i):
    import torch
    from sklearn.cluster import KMeans
    torch.set_num_threads(1); RAW.mkdir(parents=True, exist_ok=True); A = automata()[i]; torch.manual_seed(37_910 + i); rng = np.random.default_rng(37_910 + i); m = build(); opt = torch.optim.AdamW(m.parameters(), lr=1e-3, weight_decay=.01)
    sch = torch.optim.lr_scheduler.LambdaLR(opt, lambda s: min(1., (s + 1) / 500) * .5 * (1 + np.cos(np.pi * s / STEPS))); bce = torch.nn.functional.binary_cross_entropy_with_logits
    for s in range(STEPS):
        X, _, Y = sample(A, 64, int(min(T0, 8 + (T0 - 8) * s / (.5 * STEPS))), rng); loss = bce(m(torch.tensor(X))[..., 0], torch.tensor(Y, dtype=torch.float32)); opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(m.parameters(), 1.); opt.step(); sch.step()
    m.eval(); r = dict(idx=i, group=A["group"], k=len(A["O"]), acc={}, majority={}); te = np.random.default_rng(37_950 + i)
    def pred(X):
        with torch.no_grad(): return m(torch.tensor(X))[..., 0].numpy() > 0
    for T in LENS: X, Q, Y = sample(A, 300, T, te); r["acc"][T] = sba(pred(X) == (Y == 1), Q); r["majority"][T] = float(max(Y.mean(), 1 - Y.mean()))
    X, Q, Y = sample(A, 400, T0, te); Hs, y, succ, first = S184.points(m, X, L); H = Hs.reshape(-1, Hs.shape[-1]); Ms = {}
    for K in S184.KS: km = KMeans(K, n_init=4, random_state=i).fit(H); Ms[K] = S184.build_machine(km, Hs, y, succ, first, K, L)
    eq = lambda M: bool(S180.equivalent(np.array(A["D"]), A["O"], 0, *M)); d, o, c0 = Ms[48]; X, Q, Y = sample(A, 1000, T0, te); P = pred(X); c = np.full(len(X), c0); Z = np.zeros(X.shape, int); dt = np.array([d[j] for j in sorted(d)]); ot = np.array([o[j] for j in sorted(o)])
    for t in range(T0): c = dt[c, X[:, t]]; Z[:, t] = ot[c]
    bb = blackbox(lambda ws: [int(pred(np.array([w]))[0, -1]) for w in ws])
    r.update(exact=eq(Ms[48]), size=int(S180.moore_min(*Ms[48])), stable=all(S181.mach_equiv(Ms[a], Ms[b], L) for a, b in ((32, 48), (48, 64), (32, 64))), fidelity=float((Z == P).mean()), blackbox_exact=bool(bb is not None and eq(bb)))
    (RAW / f"{i}.json").write_text(json.dumps(r)); torch.save(m.state_dict(), RAW / f"{i}.pt"); print(r, flush=True)

def analyse():
    R = [json.loads((RAW / f"{i}.json").read_text()) for i in range(3 * NG)]; ok = [r for r in R if r["acc"]["30"] >= .98]; I = [r for r in ok if r["group"] == "in"]; U = [r for r in ok if r["group"] != "in"]; C = [r for r in ok if r["stable"] and r["fidelity"] >= .99]
    V = lambda a, b: "HELD" if a else "BROKEN" if b else "NEITHER"; f = lambda S, k: float(np.mean([r[k] for r in S])) if S else None; md = lambda S, T: float(np.median([r["acc"][T] for r in S])) if S else None; gi, gu = len(I) >= 6, len(U) >= 6; ei, eu = f(I, "exact"), f(U, "exact"); li, lu = md(I, "120"), md(U, "120"); pc = f(C, "exact"); nv = "NO VERDICT"
    res = dict(groups={g: dict(fitted=len(S := [r for r in ok if r["group"] == g]), exact=f(S, "exact"), stable=f(S, "stable"), blackbox_exact=f(S, "blackbox_exact"), size=[r["size"] for r in S], acc={T: md(S, str(T)) for T in LENS}) for g in GROUPS}, fitted_in=len(I), fitted_out=len(U), exact_in=ei, exact_out=eu, len120_in=li, len120_out=lu, certified=len(C), certified_precision=pc,
        verdicts={"H379.1": V(ei >= .75, ei <= .4) if gi else nv, "H379.2": V(ei - eu >= .4, ei - eu <= 0) if gi and gu else nv, "H379.3": V(li >= .95 and li - lu >= .1, li - lu <= 0) if gi and gu else nv, "H379.4": V(pc >= 1, pc < .9) if len(C) >= 6 else nv}, rows=R)
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps({k: v for k, v in res.items() if k != "rows"}, indent=1))

if __name__ == "__main__":
    run(int(sys.argv[2])) if sys.argv[1] == "run" else analyse()
