"""Spike 262: early dynamics of the transformer law. See SPIKE_262_REPORT.md."""
import json, pathlib, sys
import numpy as np
from experiments import spike139 as S139
from experiments import spike210 as S210
from experiments import spike228 as S228
from experiments import spike230 as S230
from experiments import spike247 as S247
from experiments.spike228 import NT, SEEDS, D, FF, STEPS, n, K

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT_RAW = ROOT / "experiments" / "results" / "spike262_raw"
OUT = ROOT / "experiments" / "results" / "spike262.json"


def run():
    import torch
    torch.manual_seed(26_200); torch.set_num_threads(2); OUT_RAW.mkdir(parents=True, exist_ok=True)
    T = json.loads((S139.RAW / "runs.json").read_text())["tasks"][:NT]; B = NT * SEEDS
    bits = torch.tensor([[(x >> i) & 1 for i in range(n)] for x in range(K)])                       # (16, 4)
    Y = torch.tensor([[(f >> x) & 1 for x in range(K)] for f, _, _ in T for _ in range(SEEDS)], dtype=torch.float32)
    C = torch.tensor([[(c >> x) & 1 for x in range(K)] for _, c, _ in T for _ in range(SEEDS)], dtype=torch.float32)
    P = lambda *s: torch.nn.Parameter(torch.randn(*s) * (1 / np.sqrt(s[-2] if len(s) > 2 else D)))
    prm = {"emb": torch.nn.Parameter(torch.randn(B, 2, D) * 0.5), "pos": torch.nn.Parameter(torch.randn(B, n, D) * 0.5),
           "out": torch.nn.Parameter(torch.randn(B, D) / np.sqrt(D))}
    for l in range(2):
        for nm in ("q", "k", "v", "o"):
            prm[f"{nm}{l}"] = P(B, D, D)
        prm[f"f1{l}"] = P(B, D, FF); prm[f"f2{l}"] = P(B, FF, D)
    ln = lambda x: (x - x.mean(-1, keepdim=True)) / (x.std(-1, keepdim=True) + 1e-5)

    def forward():
        x = prm["emb"][torch.arange(B)[:, None, None], bits[None].expand(B, K, n)] + prm["pos"][:, None]   # (B,16,4,D)
        for l in range(2):
            h = ln(x)
            q = torch.einsum("bxtd,bde->bxte", h, prm[f"q{l}"]); k = torch.einsum("bxtd,bde->bxte", h, prm[f"k{l}"])
            v = torch.einsum("bxtd,bde->bxte", h, prm[f"v{l}"])
            a = torch.softmax(torch.einsum("bxte,bxse->bxts", q, k) / np.sqrt(D), -1)
            x = x + torch.einsum("bxte,bed->bxtd", torch.einsum("bxts,bxse->bxte", a, v), prm[f"o{l}"])
            x = x + torch.einsum("bxtf,bfd->bxtd", torch.tanh(torch.einsum("bxtd,bdf->bxtf", ln(x), prm[f"f1{l}"])), prm[f"f2{l}"])
        return torch.einsum("bxd,bd->bx", ln(x).mean(2), prm["out"])
    opt = torch.optim.Adam(prm.values(), lr=3e-3)
    snaps = {}
    for s in range(1, 1501):
        z = forward(); loss = (torch.nn.functional.binary_cross_entropy_with_logits(z, Y, reduction="none") * C).sum() / C.sum()
        opt.zero_grad(); loss.backward(); opt.step()
        if s in (50, 100, 200, 400, 800, 1500):
            with torch.no_grad():
                o = (forward() >= 0).numpy(); fi = ((o == Y.numpy().astype(bool)) | (C.numpy() == 0)).all(1)
            snaps[s] = {"nets": S139.bits(o).tolist(), "fit": fi.tolist(), "loss": float(loss)}
            OUT_RAW.mkdir(parents=True, exist_ok=True); (OUT_RAW / "long.json").write_text(json.dumps(snaps)); print("snap", s, float(fi.mean()), float(loss), flush=True)
        if s % 300 == 0:
            print(s, float(loss), flush=True)


def analyse():
    from cerp import loglin
    S210.FEATS.update(S230.feats()); L = json.loads((OUT_RAW / "long.json").read_text()); res = {"points": {}}
    final = np.array(L["1500"]["nets"]); CH = ("50", "100", "200", "400", "800", "1500")
    for t in CH:
        fit = np.array(L[t]["fit"], bool); p = {"fit": float(fit.mean()), "loss": L[t]["loss"]}
        if fit.mean() >= 0.5:
            tmp = OUT_RAW / f"_{t}.json"; tmp.write_text(json.dumps(L[t])); R, _ = S247.rows_for(tmp); tmp.unlink()
            p["beta_TV"] = float(loglin.fit(S210.groups(R, "L_TV", "nets"), 1)[0][0])
        p["same_as_final"] = float((np.array(L[t]["nets"])[fit] == final[fit]).mean()) if fit.any() else None
        res["points"][t] = p
    P = res["points"]; first = next((t for t in CH[:-1] if "beta_TV" in P[t]), None); r6 = lambda x: round(x, 6)
    if first is None:
        v1 = "NO VERDICT"; ratio = None
    else:
        ratio = P["1500"]["beta_TV"] / P[first]["beta_TV"]; v1 = "HELD" if r6(ratio) >= 1.30 else "BROKEN" if ratio <= 1.0 else "NEITHER"
    ft = first or "1500"; fitf = np.array(L[ft]["fit"], bool); changed = float((np.array(L[ft]["nets"])[fitf] != final[fitf]).mean())
    v2 = "HELD" if r6(changed) <= 0.20 else "BROKEN" if changed >= 0.50 else "NEITHER"
    res.update({"first_fitted": first, "ratio": ratio, "changed_after_first_fit": changed, "verdicts": {"H262.1": v1, "H262.2": v2}})
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
