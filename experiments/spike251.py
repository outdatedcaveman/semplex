"""Spike 251: transformers with 30 seeds per task (40 tasks). See SPIKE_251_REPORT.md."""
import json, math, pathlib, sys
import numpy as np
from cerp import loglin
from experiments import spike139 as S139
from experiments import spike210 as S210
from experiments import spike228 as S228
from experiments import spike230 as S230
from experiments import spike244 as S244
from experiments.spike228 import D, FF, STEPS, n, K
NT, SEEDS = 40, 30

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT_RAW = ROOT / "experiments" / "results" / "spike251_raw"
OUT = ROOT / "experiments" / "results" / "spike251.json"


def run():
    import torch
    torch.manual_seed(25_100); torch.set_num_threads(2); OUT_RAW.mkdir(parents=True, exist_ok=True)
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
    for s in range(STEPS):
        z = forward(); loss = (torch.nn.functional.binary_cross_entropy_with_logits(z, Y, reduction="none") * C).sum() / C.sum()
        opt.zero_grad(); loss.backward(); opt.step()
        if s % 300 == 0:
            print(s, float(loss), flush=True)
    with torch.no_grad():
        out = (forward() >= 0).numpy(); fit = ((out == Y.numpy().astype(bool)) | (C.numpy() == 0)).all(1)
    print("fit", float(fit.mean()), flush=True)
    (OUT_RAW / "tf30.json").write_text(json.dumps({"nets": S139.bits(out).tolist(), "fit": fit.tolist()}))




def rows_for(path, seeds, nt):
    tfj = json.loads(path.read_text()); R, _ = S230.rows(); R = [r for r in R if r["task"] < nt]
    for r in R:
        i = r["task"]; idx = {c["g"]: t for t, c in enumerate(r["comps"])}; cnt = np.zeros(len(r["comps"]))
        for j in range(seeds):
            g = tfj["nets"][i * seeds + j]
            if tfj["fit"][i * seeds + j] and g in idx:
                cnt[idx[g]] += 1
        r["nets"] = cnt.tolist()
    return R, float(np.mean(tfj["fit"]))


def analyse():
    S210.FEATS.update(S230.feats()); LS = (0.25, 0.5, 1, 2, 4)
    for l in LS:
        fn = S244.kcost(np.exp(-S244.HAM / l)); S210.FEATS[f"L_H{l}"] = (lambda fn: lambda c, m: [-fn(c["g"])] if "g" in c else [0.0])(fn)
    R, fr = rows_for(OUT_RAW / "tf30.json", SEEDS, NT)
    ll = {f: S210.heldout(R, f)[0] for f in ("L_0", "L_TV", "L_MS")}
    A = [r for r in R if r["task"] % 2 == 0]; B = [r for r in R if r["task"] % 2 == 1]; ev = []
    for fr_, er in ((A, B), (B, A)):
        best = max(LS, key=lambda l: -loglin.fit(S210.groups(fr_, f"L_H{l}", "nets"), 1)[1])
        th = loglin.fit(S210.groups(fr_, f"L_H{best}", "nets"), 1)[0]; ev.append(-S210.nll_per_run(th, S210.groups(er, f"L_H{best}", "nets")))
    ll["L_Ham"] = float(np.mean(ev)); ceil = S244.ceiling(R); best = max(v for k, v in ll.items() if k != "L_0")
    b30 = float(loglin.fit(S210.groups(R, "L_TV", "nets"), 1)[0][0])
    R5, _ = rows_for(S228.RAW / "tf_nets.json", 5, NT); b5 = float(loglin.fit(S210.groups(R5, "L_TV", "nets"), 1)[0][0])
    rel = abs(b30 - b5) / abs(b5); d1 = ceil - best; r6 = lambda x: round(x, 6); ok = fr >= 0.5; nv = lambda s: "NO VERDICT" if not ok else s
    res = {"fit": fr, "ll": ll, "ceiling": ceil, "ceiling_minus_best": d1, "beta_TV_30": b30, "beta_TV_5": b5, "rel": rel,
           "verdicts": {"H251.1": nv("HELD" if r6(d1) >= 0.30 else "BROKEN" if d1 < 0.10 else "NEITHER"),
                        "H251.2": nv("HELD" if r6(rel) <= 0.20 else "BROKEN" if rel > 0.40 else "NEITHER")}}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
