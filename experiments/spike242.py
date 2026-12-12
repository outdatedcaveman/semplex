"""Spike 242: ALiBi redo of Spikes 236-237. See SPIKE_242_REPORT.md."""
import json, math, pathlib, sys
import numpy as np
from experiments import spike231 as S231
from experiments import spike232 as S232
from experiments import spike233 as S233

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike242_raw"
OUT = ROOT / "experiments" / "results" / "spike242.json"
NT, SEEDS, L, M, D, FF = 60, 10, 48, 8, 32, 64


def run(arm, threads=2):
    import torch
    torch.manual_seed(23_800 + (arm == "loop")); torch.set_num_threads(threads)
    T = S233.tasks(); B = NT * SEEDS; nl = 1 if arm == "loop" else 2; reps = 4 if arm == "loop" else 1
    S = torch.tensor([t["prefix"] for t in T for _ in range(SEEDS)], dtype=torch.float32)
    P = lambda *s: torch.nn.Parameter(torch.randn(B, *s) / math.sqrt(s[0]))
    prm = {"emb": torch.nn.Parameter(torch.randn(B, D) * 0.5),
           "out": torch.nn.Parameter(torch.randn(B, D) / math.sqrt(D))}
    for l in range(nl):
        for nm in ("q", "k", "v", "o"):
            prm[f"{nm}{l}"] = P(D, D)
        prm[f"f1{l}"] = P(D, FF); prm[f"f2{l}"] = P(FF, D)
    ln = lambda x: (x - x.mean(-1, keepdim=True)) / (x.std(-1, keepdim=True) + 1e-5)

    def logits(X):
        Tn = X.shape[1]; x = X[:, :, None] * prm["emb"][:, None]
        mask = torch.triu(torch.ones(Tn, Tn, dtype=torch.bool), 1); ar = torch.arange(Tn); alibi = -0.25 * (ar[:, None] - ar[None, :]).clamp(min=0).float()
        for l in [i % nl for i in range(nl * reps)]:
            h = ln(x)
            q = torch.einsum("btd,bde->bte", h, prm[f"q{l}"]); k = torch.einsum("btd,bde->bte", h, prm[f"k{l}"]); v = torch.einsum("btd,bde->bte", h, prm[f"v{l}"])
            a = torch.einsum("bte,bse->bts", q, k) / math.sqrt(D) + alibi; a = torch.softmax(a.masked_fill(mask, -1e9), -1)
            x = x + torch.einsum("bte,bed->btd", torch.einsum("bts,bse->bte", a, v), prm[f"o{l}"])
            x = x + torch.einsum("btf,bfd->btd", torch.tanh(torch.einsum("btd,bdf->btf", ln(x), prm[f"f1{l}"])), prm[f"f2{l}"])
        return torch.einsum("btd,bd->bt", ln(x), prm["out"])
    X = 2 * S - 1; opt = torch.optim.Adam(prm.values(), lr=3e-3)
    for it in range(2000):
        loss = torch.nn.functional.binary_cross_entropy_with_logits(logits(X[:, :-1]), S[:, 1:], reduction="none").mean(1).sum()
        opt.zero_grad(); loss.backward(); opt.step()
        if it % 500 == 0:
            print(arm, it, loss.item() / B, flush=True)
    with torch.no_grad():
        fit = ((logits(X[:, :-1]) > 0).float() == S[:, 1:]).all(1); seq = X.clone(); gen = []
        for _ in range(M):
            y = (logits(seq)[:, -1] > 0).float(); gen.append(y); seq = torch.cat([seq, (2 * y - 1)[:, None]], 1)
        code = (torch.stack(gen, 1).int() * (1 << torch.arange(M))).sum(1)
    RAW.mkdir(parents=True, exist_ok=True)
    (RAW / f"{arm}.json").write_text(json.dumps({"fit": fit.tolist(), "cont": code.tolist()}))
    print(arm, "fit", float(fit.float().mean()), flush=True)


def arm_stats(arm, base):
    R = json.loads((RAW / f"{arm}.json").read_text()); fit = np.array(R["fit"], bool); cont = np.array(R["cont"]); rows = []
    for i, b in enumerate(base):
        cnt = np.zeros(256)
        for j in range(SEEDS):
            if fit[i * SEEDS + j]:
                cnt[cont[i * SEEDS + j]] += 1
        rows.append({**b, "cnt": cnt})
    if fit.mean() < 0.5:  # pre-verdict fix: with almost no fitted runs the guard fails and laws cannot be fitted
        return {"fit": float(fit.mean()), "agree": None, "ll": None, "delta": float("nan"), "share_minFC": float("nan"), "share_MKmax": float("nan")}
    ll = {nm: S232.heldout(rows, names, 1.0)[0] for nm, names in (("MK", ["MK"]), ("FC", ["FC"]))}
    tot = sum(r["cnt"].sum() for r in rows)
    agree = float(np.mean([(np.bincount(cont[i * SEEDS:(i + 1) * SEEDS][fit[i * SEEDS:(i + 1) * SEEDS]], minlength=256) ** 2).sum() / max(1, fit[i * SEEDS:(i + 1) * SEEDS].sum()) ** 2 for i in range(len(base))]))
    return {"fit": float(fit.mean()), "agree": agree, "ll": ll, "delta": ll["FC"] - ll["MK"],
            "share_minFC": float(sum(r["cnt"][r["FC"] == r["FC"].min()].sum() for r in rows) / tot),
            "share_MKmax": float(sum(r["cnt"][r["MK"] == r["MK"].min()].sum() for r in rows) / tot)}


def analyse():
    T = S233.tasks()
    base = [{"task": i, "FC": np.array([S231.fc(S231.word(t["prefix"], c)) for c in range(256)]),
             "MK": np.array([S231.mk(t["prefix"], c) for c in range(256)])} for i, t in enumerate(T)]
    A = {a: arm_stats(a, base) for a in ("std", "loop")}; ok = min(A[a]["fit"] for a in A) >= 0.5 and min(A[a]["agree"] or 0 for a in A) >= 0.3; r6 = lambda x: round(x, 6)
    dS = A["std"]["delta"]; dd = A["loop"]["delta"] - dS; ds = A["loop"]["share_minFC"] - A["std"]["share_minFC"]
    nv = lambda s: "NO VERDICT" if not ok else s
    v = {"H242.1": nv("HELD" if dS <= 0 else "BROKEN" if r6(dS) >= 0.5 else "NEITHER"),
         "H242.2": nv("HELD" if r6(dd) >= 0.30 else "BROKEN" if dd <= 0 else "NEITHER"),
         "H242.3": nv("HELD" if r6(ds) >= 0.10 else "BROKEN" if ds <= 0 else "NEITHER")}
    res = {"arms": A, "d_delta": dd, "d_share": ds, "verdicts": v}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    a = sys.argv[1]
    run(a) if a in ("std", "loop") else analyse()
