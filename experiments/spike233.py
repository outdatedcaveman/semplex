"""Spike 233: complexity vs frequency on decorrelated prefixes (R1). See SPIKE_233_REPORT.md."""
import json, math, pathlib, sys
import numpy as np
from experiments import spike231 as S231
from experiments import spike232 as S232

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike233_raw"
OUT = ROOT / "experiments" / "results" / "spike233.json"
NT, SEEDS, L, M, H = 60, 10, 48, 8, 16


def tm(i):
    return bin(i).count("1") & 1


def pdw(N):
    w = [0]
    while len(w) < N:
        w = [b for x in w for b in ((0, 1) if x == 0 else (0, 0))]
    return w


PD = pdw(4096)


def candidate(fam, rng):
    if fam == 0:
        o = int(rng.integers(0, 2000)); return [tm(o + i) for i in range(L)]
    if fam == 1:
        p = int(rng.integers(3, 8)); base = rng.integers(0, 2, p)
        while base.min() == base.max():
            base = rng.integers(0, 2, p)
        w = [int(base[i % p]) for i in range(L)]; k = int(rng.integers(0, L // 2)); w[k] ^= 1; return w
    if fam == 2:
        P = rng.uniform(0.1, 0.9, 4); w = [int(rng.integers(0, 2)), int(rng.integers(0, 2))]
        while len(w) < L:
            w.append(int(rng.random() < P[2 * w[-2] + w[-1]]))
        return w
    o = int(rng.integers(0, 3000)); return PD[o:o + L]


def tasks():
    cache = RAW / "tasks.json"
    if cache.exists():
        return json.loads(cache.read_text())
    rng = np.random.default_rng(23_300); T = []; fam = 0; tried = 0
    while len(T) < NT:
        w = candidate(fam, rng); tried += 1
        F = np.array([S231.fc(S231.word(w, c)) for c in range(256)]); MKv = np.array([S231.mk(w, c) for c in range(256)])
        minf = set(np.where(F == F.min())[0]); amk = set(np.where(MKv == MKv.min())[0])
        if not (minf & amk) and w not in [t["prefix"] for t in T]:
            T.append({"fam": fam, "prefix": w})
        fam = (fam + 1) % 4
    RAW.mkdir(parents=True, exist_ok=True); cache.write_text(json.dumps(T))
    print("tasks", len(T), "tried", tried, "per family", [sum(t["fam"] == f for t in T) for f in range(4)], flush=True)
    return T


def run():
    import torch
    torch.manual_seed(23_301); T = tasks(); B = NT * SEEDS
    S = torch.tensor([t["prefix"] for t in T for _ in range(SEEDS)], dtype=torch.float32); X = 2 * S - 1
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
        return torch.stack(out, 1)
    opt = torch.optim.Adam(P.values(), lr=0.01)
    for it in range(2000):
        loss = torch.nn.functional.binary_cross_entropy_with_logits(logits(X[:, :-1]), S[:, 1:], reduction="none").mean(1).sum()
        opt.zero_grad(); loss.backward(); opt.step()
        if it % 500 == 0:
            print(it, loss.item() / B, flush=True)
    with torch.no_grad():
        fit = ((logits(X[:, :-1]) > 0).float() == S[:, 1:]).all(1)
        h = torch.zeros(B, H)
        for t in range(L):
            h = step(h, X[:, t])
        gen = []
        for _ in range(M):
            y = ((h * P["v"]).sum(1) + P["c"] > 0).float(); gen.append(y); h = step(h, 2 * y - 1)
        code = (torch.stack(gen, 1).int() * (1 << torch.arange(M))).sum(1)
    (RAW / "gru.json").write_text(json.dumps({"fit": fit.tolist(), "cont": code.tolist()}))
    print("fit", float(fit.float().mean()), flush=True)


def analyse():
    T = tasks(); R = json.loads((RAW / "gru.json").read_text()); fit = np.array(R["fit"], bool); cont = np.array(R["cont"]); rows = []
    for i, t in enumerate(T):
        cnt = np.zeros(256)
        for j in range(SEEDS):
            if fit[i * SEEDS + j]:
                cnt[cont[i * SEEDS + j]] += 1
        rows.append({"task": i, "fam": t["fam"], "cnt": cnt, "FC": np.array([S231.fc(S231.word(t["prefix"], c)) for c in range(256)]),
                     "MK": np.array([S231.mk(t["prefix"], c) for c in range(256)])})
    ll = {}; th = {}
    for nm, names in (("MK", ["MK"]), ("FC", ["FC"]), ("BOTH", ["FC", "MK"])):
        ll[nm], th[nm] = S232.heldout(rows, names, 1.0)
    tot = sum(r["cnt"].sum() for r in rows)
    sfc = sum(r["cnt"][r["FC"] == r["FC"].min()].sum() for r in rows) / tot
    smk = sum(r["cnt"][r["MK"] == r["MK"].min()].sum() for r in rows) / tot
    fam = {f: {"runs": float(sum(r["cnt"].sum() for r in rows if r["fam"] == f)),
               "share_minFC": float(sum(r["cnt"][r["FC"] == r["FC"].min()].sum() for r in rows if r["fam"] == f) / max(1, sum(r["cnt"].sum() for r in rows if r["fam"] == f))),
               "share_MKmax": float(sum(r["cnt"][r["MK"] == r["MK"].min()].sum() for r in rows if r["fam"] == f) / max(1, sum(r["cnt"].sum() for r in rows if r["fam"] == f)))} for f in range(4)}
    fr = float(fit.mean()); ok = fr >= 0.5; r6 = lambda x: round(x, 6)
    d1 = ll["FC"] - ll["MK"]; d2 = ll["BOTH"] - ll["MK"]; d3 = float(sfc - smk)
    nv = lambda s: "NO VERDICT" if not ok else s
    v = {"H233.1": nv("HELD" if r6(d1) >= 0.10 else "BROKEN" if r6(d1) <= -0.10 else "NEITHER"),
         "H233.2": nv("HELD" if r6(d2) >= 0.10 else "BROKEN" if d2 < 0.03 else "NEITHER"),
         "H233.3": nv("HELD" if r6(d3) >= 0.10 else "BROKEN" if r6(d3) <= -0.10 else "NEITHER")}
    res = {"fit_rate": fr, "ll": ll, "theta": th, "d_FC_MK": d1, "d_BOTH_MK": d2, "share_minFC": float(sfc), "share_MKmax": float(smk),
           "d_share": d3, "families": fam, "verdicts": v}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"tasks": tasks, "run": run, "analyse": analyse}[sys.argv[1]]()
