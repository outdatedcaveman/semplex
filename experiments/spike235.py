"""Spike 235: measured representation cost (min weight norm) of transformers and MLPs as the selection energy. See SPIKE_235_REPORT.md."""
import json, pathlib, sys
import numpy as np
from experiments import spike210 as S210
from experiments import spike221 as S221
from experiments import spike230 as S230

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike235_raw"
OUT = ROOT / "experiments" / "results" / "spike235.json"
NT, n, K, D, FF, W, LAM, STEPS = 100, 4, 16, 32, 64, 32, 1e-3, 2000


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

    norm = lambda: sum((v.reshape(B, -1) ** 2).sum(1) for v in prm.values())
    opt = torch.optim.Adam(prm.values(), lr=3e-3 if arch == "tf" else 1e-2)
    for s in range(STEPS):
        loss = torch.nn.functional.binary_cross_entropy_with_logits(forward(), Y, reduction="none").mean(1) + LAM * norm()
        opt.zero_grad(); loss.sum().backward(); opt.step()
        if s % 500 == 0:
            print(arch, s, float(loss.mean()), flush=True)
    with torch.no_grad():
        fit = ((forward() >= 0).float() == Y).all(1); R = norm()
    RAW.mkdir(parents=True, exist_ok=True)
    (RAW / f"R_{arch}.json").write_text(json.dumps({"cand": CG, "R": R.tolist(), "fit": fit.tolist()}))
    print(arch, "fit", float(fit.float().mean()), flush=True)


def costs(arch):
    d = json.loads((RAW / f"R_{arch}.json").read_text()); out = {}
    by = {}
    for (t, g), r, f in zip(d["cand"], d["R"], d["fit"]):
        by.setdefault(t, []).append((g, r, f))
    for t, L in by.items():
        mx = max([r for _, r, f in L if f], default=1.0)
        for g, r, f in L:
            out[(t, g)] = r if f else 1.5 * mx
    return out, float(np.mean(d["fit"]))


def analyse():
    from scipy.stats import spearmanr
    RT, ft = costs("tf"); RM, fm = costs("mlp")
    tf, mlp = S230.rows()
    for R in (tf, mlp):
        for r in R:
            for c in r["comps"]:
                c["RT"] = RT[(r["task"], c["g"])]; c["RM"] = RM[(r["task"], c["g"])]
    S210.FEATS.update(S230.feats())
    S210.FEATS.update({"L_RT": lambda c, m: [-c.get("RT", 0.0)], "L_RM": lambda c, m: [-c.get("RM", 0.0)]})
    L = {}
    for who, R in (("transformer", tf), ("mlp", mlp)):
        L[who] = {f: S210.heldout(R, f)[0] for f in ("L_0", "L_TV", "L_MS", "L_PN", "L_RT", "L_RM")}
    t, m = L["transformer"], L["mlp"]; r6 = lambda x: round(x, 6)
    d1 = t["L_RT"] - t["L_MS"]; a = t["L_RT"] - t["L_RM"]; b = m["L_RM"] - m["L_RT"]; d3 = m["L_RM"] - m["L_PN"]
    allc = [c for r in mlp for c in r["comps"]]
    rho = float(spearmanr([c["RM"] for c in allc], [c.get("P", 0.0) for c in allc]).correlation)
    v = {"H235.1": "HELD" if r6(d1) >= 0.10 else ("BROKEN" if t["L_RT"] <= t["L_TV"] else "NEITHER"),
         "H235.2": "HELD" if r6(a) >= 0.10 and r6(b) >= 0.10 else ("BROKEN" if a <= 0 or b <= 0 else "NEITHER"),
         "H235.3": "HELD" if r6(d3) >= -0.15 else ("BROKEN" if d3 < -0.40 else "NEITHER")}
    res = {"fit_rate": {"tf": ft, "mlp": fm}, "ll": L, "d_RT_MS": d1, "d_tf_RT_RM": a, "d_mlp_RM_RT": b, "d_mlp_RM_PN": d3,
           "rho_RM_PN": rho, "verdicts": v}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"tf": lambda: train("tf"), "mlp": lambda: train("mlp", 1), "analyse": analyse}[sys.argv[1]]()
