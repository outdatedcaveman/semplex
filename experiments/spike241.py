"""Spike 241: scale-free path costs (distance from init, time to fit). See SPIKE_241_REPORT.md."""
import json, pathlib, sys
import numpy as np
from experiments import spike210 as S210
from experiments import spike221 as S221
from experiments import spike230 as S230

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike241_raw"
OUT = ROOT / "experiments" / "results" / "spike241.json"
NT, n, K, D, FF, W, LAM, STEPS = 100, 4, 16, 32, 64, 32, 0.0, 2000


def candidates():
    rows = [r for r in json.loads((S210.RAW / "rows.json").read_text()) if r["task"] < NT]
    return [(r["task"], c["g"]) for r in rows for c in r["comps"]]


def train(arch, threads=3):
    import torch
    torch.manual_seed(23_500); torch.set_num_threads(threads)
    CG = candidates(); B = len(CG); tasks = sorted({t for t, _ in CG}); tix = {t: i for i, t in enumerate(tasks)}
    rep = torch.tensor([tix[t] for t, _ in CG])
    bits = torch.tensor([[(x >> i) & 1 for i in range(n)] for x in range(K)])
    Y = torch.tensor([[(g >> x) & 1 for x in range(K)] for _, g in CG], dtype=torch.float32)
    NTk = len(tasks)
    if arch == "tf":
        P = lambda *s: torch.randn(NTk, *s) * (1 / np.sqrt(s[-2] if len(s) > 1 else D))
        init = {"emb": torch.randn(NTk, 2, D) * 0.5, "pos": torch.randn(NTk, n, D) * 0.5, "out": torch.randn(NTk, D) / np.sqrt(D)}
        for l in range(2):
            for nm in ("q", "k", "v", "o"):
                init[f"{nm}{l}"] = P(D, D)
            init[f"f1{l}"] = P(D, FF); init[f"f2{l}"] = P(FF, D)
    else:
        init = {"W1": torch.randn(NTk, W, n) * 0.5, "b1": torch.randn(NTk, W) * 0.5, "W2": torch.randn(NTk, W) * 0.5, "b2": torch.zeros(NTk)}
    prm = {k: torch.nn.Parameter(v[rep].clone()) for k, v in init.items()}
    ln = lambda x: (x - x.mean(-1, keepdim=True)) / (x.std(-1, keepdim=True) + 1e-5)
    XS = (2 * bits - 1).float()

    def forward():
        if arch == "mlp":
            h = torch.tanh(torch.einsum("bhn,xn->bxh", prm["W1"], XS) + prm["b1"][:, None]); return torch.einsum("bxh,bh->bx", h, prm["W2"]) + prm["b2"][:, None]
        x = prm["emb"][torch.arange(B)[:, None, None], bits[None].expand(B, K, n)] + prm["pos"][:, None]
        for l in range(2):
            h = ln(x)
            q = torch.einsum("bxtd,bde->bxte", h, prm[f"q{l}"]); k = torch.einsum("bxtd,bde->bxte", h, prm[f"k{l}"])
            v = torch.einsum("bxtd,bde->bxte", h, prm[f"v{l}"])
            a = torch.softmax(torch.einsum("bxte,bxse->bxts", q, k) / np.sqrt(D), -1)
            x = x + torch.einsum("bxte,bed->bxtd", torch.einsum("bxts,bxse->bxte", a, v), prm[f"o{l}"])
            x = x + torch.einsum("bxtf,bfd->bxtd", torch.tanh(torch.einsum("bxtd,bdf->bxtf", ln(x), prm[f"f1{l}"])), prm[f"f2{l}"])
        return torch.einsum("bxd,bd->bx", ln(x).mean(2), prm["out"])

    th0 = {k: v.detach().clone() for k, v in prm.items()}
    dist = lambda: sum(((v - th0[k]).reshape(B, -1) ** 2).sum(1) for k, v in prm.items())
    tfit = torch.full((B,), STEPS + 1.0)
    opt = torch.optim.Adam(prm.values(), lr=3e-3 if arch == "tf" else 1e-2)
    for s in range(STEPS):
        zz = forward(); loss = torch.nn.functional.binary_cross_entropy_with_logits(zz, Y, reduction="none").mean(1)
        with torch.no_grad():
            ok = ((zz >= 0).float() == Y).all(1); tfit = torch.where(ok & (tfit > STEPS), torch.full_like(tfit, float(s)), tfit)
        opt.zero_grad(); loss.sum().backward(); opt.step()
        if s % 500 == 0:
            print(arch, s, float(loss.mean()), flush=True)
    with torch.no_grad():
        fit = ((forward() >= 0).float() == Y).all(1); R = dist()
    RAW.mkdir(parents=True, exist_ok=True)
    (RAW / f"R_{arch}.json").write_text(json.dumps({"cand": CG, "R": R.tolist(), "T": tfit.tolist(), "fit": fit.tolist()}))
    print(arch, "fit", float(fit.float().mean()), flush=True)


def costs(arch, key="R"):
    d = json.loads((RAW / f"R_{arch}.json").read_text()); out = {}
    by = {}
    for (t, g), r, f in zip(d["cand"], d[key], d["fit"]):
        by.setdefault(t, []).append((g, r, f))
    for t, L in by.items():
        mx = max([r for _, r, f in L if f], default=1.0)
        for g, r, f in L:
            out[(t, g)] = r if f else 1.5 * mx
    return out, float(np.mean(d["fit"]))


def analyse():
    from scipy.stats import spearmanr
    C = {}
    for arch in ("tf", "mlp"):
        for key in ("R", "T"):
            C[(arch, key)], _ = costs(arch, key)
    fr = {a: float(np.mean(json.loads((RAW / f"R_{a}.json").read_text())["fit"])) for a in ("tf", "mlp")}
    tf, mlp = S230.rows()
    names = {("tf", "R"): "TD", ("tf", "T"): "TT", ("mlp", "R"): "MD", ("mlp", "T"): "MT"}
    for R in (tf, mlp):
        for r in R:
            for c in r["comps"]:
                for k, nm in names.items():
                    c[nm] = C[k][(r["task"], c["g"])]
    S210.FEATS.update(S230.feats())
    for nm in names.values():
        S210.FEATS["L_" + nm] = (lambda nm: lambda c, m: [-c.get(nm, 0.0)])(nm)
    L = {who: {f: S210.heldout(R, f)[0] for f in ["L_0", "L_TV", "L_MS", "L_PN"] + ["L_" + v for v in names.values()]} for who, R in (("transformer", tf), ("mlp", mlp))}
    t = L["transformer"]; r6 = lambda x: round(x, 6)
    best = max(("TD", "TT"), key=lambda k: t["L_" + k]); bv = t["L_" + best]; mirror = {"TD": "MD", "TT": "MT"}[best]
    d1 = bv - t["L_MS"]; d2 = bv - t["L_" + mirror]
    allc = [c for r in mlp for c in r["comps"]]; rho = float(spearmanr([c["MD"] for c in allc], [c.get("P", 0.0) for c in allc]).correlation)
    v = {"H241.1": "HELD" if r6(d1) >= 0.10 else ("BROKEN" if bv <= t["L_TV"] else "NEITHER"),
         "H241.2": "HELD" if r6(d2) >= 0.10 else ("BROKEN" if d2 <= 0 else "NEITHER"),
         "H241.3": "HELD" if rho >= 0.7 else ("BROKEN" if rho < 0.4 else "NEITHER")}
    res = {"fit_rate": fr, "ll": L, "best_tf_cost": best, "d_best_MS": d1, "d_best_mirror": d2, "rho_MD_PN": rho, "verdicts": v}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"tf": lambda: train("tf"), "mlp": lambda: train("mlp", 1), "analyse": analyse}[sys.argv[1]]()
