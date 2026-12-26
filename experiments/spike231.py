"""Spike 231: GRU continuations of Sturmian prefixes vs factor complexity (R1). See SPIKE_231_REPORT.md."""
import json, math, pathlib, sys
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike231_raw"
OUT = ROOT / "experiments" / "results" / "spike231.json"
NT, SEEDS, L, M, H = 60, 10, 48, 8, 16


def tasks():
    rng = np.random.default_rng(23_100); T = []
    for _ in range(NT):
        a, r = rng.uniform(0.2, 0.8), rng.uniform(0, 1)
        s = [int(math.floor((i + 1) * a + r) - math.floor(i * a + r)) for i in range(L + M)]
        T.append({"alpha": a, "rho": r, "prefix": s[:L], "true": s[L:]})
    return T


def run():
    import torch
    torch.manual_seed(23_101); T = tasks(); B = NT * SEEDS
    S = torch.tensor([t["prefix"] for t in T for _ in range(SEEDS)], dtype=torch.float32)  # B x L
    X = 2 * S - 1
    g = lambda *sh: (torch.randn(*sh) / math.sqrt(H)).requires_grad_()
    P = {k: g(B, H, H + 1) for k in ("Wz", "Wr", "Wh")}
    P.update({k: torch.zeros(B, H, requires_grad=True) for k in ("bz", "br", "bh")})
    P["v"] = g(B, H); P["c"] = torch.zeros(B, requires_grad=True)
    def step(h, x):
        u = torch.cat([x[:, None], h], 1)
        z = torch.sigmoid(torch.einsum("bij,bj->bi", P["Wz"], u) + P["bz"])
        r = torch.sigmoid(torch.einsum("bij,bj->bi", P["Wr"], u) + P["br"])
        hh = torch.tanh(torch.einsum("bij,bj->bi", P["Wh"], torch.cat([x[:, None], r * h], 1)) + P["bh"])
        return (1 - z) * h + z * hh
    def logits(Xs):
        h = torch.zeros(B, H); out = []
        for t in range(Xs.shape[1]):
            h = step(h, Xs[:, t]); out.append((h * P["v"]).sum(1) + P["c"])
        return torch.stack(out, 1), h
    opt = torch.optim.Adam(P.values(), lr=0.01)
    for it in range(2000):
        z, _ = logits(X[:, :-1])
        loss = torch.nn.functional.binary_cross_entropy_with_logits(z, S[:, 1:], reduction="none").mean(1).sum()
        opt.zero_grad(); loss.backward(); opt.step()
        if it % 500 == 0:
            print(it, float(loss) / B, flush=True)
    with torch.no_grad():
        z, h = logits(X[:, :-1]); fit = ((z > 0).float() == S[:, 1:]).all(1)
        h = torch.zeros(B, H)
        for t in range(L):
            h = step(h, X[:, t])
        gen = []
        for _ in range(M):
            y = ((h * P["v"]).sum(1) + P["c"] > 0).float(); gen.append(y); h = step(h, 2 * y - 1)
        G = torch.stack(gen, 1).int()
    code = (G * (1 << torch.arange(M))).sum(1)
    RAW.mkdir(parents=True, exist_ok=True)
    (RAW / "gru.json").write_text(json.dumps({"fit": fit.tolist(), "cont": code.tolist()}))
    print("fit", float(fit.float().mean()), flush=True)


def word(prefix, c):
    return prefix + [(c >> i) & 1 for i in range(M)]


def fc(w):
    return float(sum(len({tuple(w[i:i + k]) for i in range(len(w) - k + 1)}) for k in range(1, 9)))


def mk(prefix, c, k=3):
    w = list(prefix); cnt = {}
    for i in range(k, len(w)):
        key = tuple(w[i - k:i]); cnt.setdefault(key, [0.5, 0.5]); cnt[key][w[i]] += 1
    nll = 0.0
    for j in range(M):
        b = (c >> j) & 1; key = tuple(w[-k:]); a = cnt.setdefault(key, [0.5, 0.5])
        nll -= math.log(a[b] / (a[0] + a[1])); a[b] += 1; w.append(b)
    return nll


def analyse():
    from cerp import loglin
    T = tasks(); R = json.loads((RAW / "gru.json").read_text()); fit = np.array(R["fit"], bool); cont = np.array(R["cont"])
    rows = []
    for i, t in enumerate(T):
        cnt = np.zeros(256)
        for j in range(SEEDS):
            if fit[i * SEEDS + j]:
                cnt[cont[i * SEEDS + j]] += 1
        F = np.array([fc(word(t["prefix"], c)) for c in range(256)]); MKv = np.array([mk(t["prefix"], c) for c in range(256)])
        tc = sum(b << k for k, b in enumerate(t["true"]))
        rows.append({"task": i, "cnt": cnt, "FC": F, "MK": MKv, "true": tc})
    feats = {"U": lambda r: np.zeros((256, 1)), "MK": lambda r: -r["MK"][:, None], "FC": lambda r: -r["FC"][:, None],
             "BOTH": lambda r: np.stack([-r["FC"], -r["MK"]], 1)}
    ll = {}; th = {}
    for f, fn in feats.items():
        k = fn(rows[0]).shape[1]; A = [r for r in rows if r["task"] % 2 == 0]; Bb = [r for r in rows if r["task"] % 2 == 1]; v = []; ts = []
        for fr, er in ((A, Bb), (Bb, A)):
            G = [(r["cnt"], fn(r)) for r in fr if r["cnt"].sum()]
            t_ = np.zeros(k) if f == "U" else loglin.fit(G, k)[0]
            Ge = [(r["cnt"], fn(r)) for r in er if r["cnt"].sum()]
            v.append(-loglin._terms(np.asarray(t_, float), Ge)[0] / sum(c.sum() for c, _ in Ge)); ts.append(np.asarray(t_).tolist())
        ll[f] = float(np.mean(v)); th[f] = ts
    true_rate = float(sum(r["cnt"][r["true"]] for r in rows) / sum(r["cnt"].sum() for r in rows))
    fr = float(fit.mean()); ok = fr >= 0.7
    d1 = ll["FC"] - ll["U"]; d2 = ll["BOTH"] - ll["MK"]; r6 = lambda x: round(x, 6)
    V = lambda h, b: "NO VERDICT" if not ok else h if isinstance(h, str) else None
    v = {"H231.1": "NO VERDICT" if not ok else ("HELD" if r6(d1) >= 1.0 else "BROKEN" if d1 < 0.3 else "NEITHER"),
         "H231.2": "NO VERDICT" if not ok else ("HELD" if r6(d2) >= 0.10 else "BROKEN" if d2 < 0.03 else "NEITHER"),
         "H231.3": "NO VERDICT" if not ok else ("HELD" if true_rate >= 0.5 else "BROKEN" if true_rate < 0.2 else "NEITHER")}
    res = {"fit_rate": fr, "ll": ll, "theta": th, "d_FC_U": d1, "d_BOTH_MK": d2, "true_rate": true_rate,
           "true_min_FC_rate": float(np.mean([r["FC"][r["true"]] == r["FC"].min() for r in rows])), "verdicts": v}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
