"""Spike 257: sharpness (flip rate under relative weight noise) as the transformer cost. See SPIKE_257_REPORT.md."""
import json, pathlib, sys
import numpy as np
from experiments import spike210 as S210
from experiments import spike221 as S221
from experiments import spike230 as S230

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike257_raw"
OUT = ROOT / "experiments" / "results" / "spike257.json"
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
        base = (forward() >= 0).float(); g2 = torch.Generator().manual_seed(25_700); flips = torch.zeros(B); saved = {k: v.detach().clone() for k, v in prm.items()}
        for _ in range(16):
            for k, v in prm.items():
                rms = saved[k].reshape(B, -1).pow(2).mean(1).sqrt().reshape((B,) + (1,) * (v.dim() - 1))
                v.copy_(saved[k] + 0.1 * rms * torch.randn(v.shape, generator=g2))
            flips += ((forward() >= 0).float() != base).float().mean(1)
        for k, v in prm.items():
            v.copy_(saved[k])
        SH = flips / 16
    RAW.mkdir(parents=True, exist_ok=True)
    (RAW / f"R_{arch}.json").write_text(json.dumps({"cand": CG, "R": SH.tolist(), "T": tfit.tolist(), "fit": fit.tolist()}))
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
    ST, ft = costs("tf", "R"); SM, fm = costs("mlp", "R")
    tf, mlp = S230.rows()
    for R in (tf, mlp):
        for r in R:
            for c in r["comps"]:
                c["ST"] = ST[(r["task"], c["g"])]; c["SM"] = SM[(r["task"], c["g"])]
    S210.FEATS.update(S230.feats())
    S210.FEATS["L_ST"] = lambda c, m: [-c.get("ST", 0.0)]; S210.FEATS["L_SM"] = lambda c, m: [-c.get("SM", 0.0)]
    L = {who: {f: S210.heldout(R, f)[0] for f in ("L_0", "L_TV", "L_MS", "L_PN", "L_ST", "L_SM")} for who, R in (("transformer", tf), ("mlp", mlp))}
    allc = [c for r in tf for c in r["comps"]]
    rho_tf = float(spearmanr([c["ST"] for c in allc], [S230.tvr(c["g"], 1) for c in allc]).correlation)
    rho_mlp = float(spearmanr([c["SM"] for c in allc], [c.get("P", 0.0) for c in allc]).correlation)
    t = L["transformer"]; r6 = lambda x: round(x, 6)
    res = {"fit_rate": {"tf": ft, "mlp": fm}, "ll": L, "rho_sharpTF_TV": rho_tf, "rho_sharpMLP_PN": rho_mlp,
           "verdicts": {"H257.1": "HELD" if t["L_ST"] >= t["L_TV"] else ("BROKEN" if t["L_ST"] <= t["L_0"] + 0.30 else "NEITHER"),
                        "H257.2": "HELD" if r6(rho_tf) >= 0.50 else ("BROKEN" if rho_tf < 0.20 else "NEITHER")}}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"tf": lambda: train("tf"), "mlp": lambda: train("mlp", 1), "analyse": analyse}[sys.argv[1]]()
