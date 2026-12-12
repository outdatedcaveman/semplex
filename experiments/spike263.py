"""Spike 263: learning rate (fitting speed) and transformer beta. See SPIKE_263_REPORT.md."""
import json, pathlib, sys
import numpy as np
from cerp import loglin
from experiments import spike139 as S139
from experiments import spike210 as S210
from experiments import spike228 as S228
from experiments import spike230 as S230
from experiments import spike247 as S247
from experiments.spike228 import NT, SEEDS, D, FF, STEPS, n, K

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT_RAW = ROOT / "experiments" / "results" / "spike263_raw"
OUT = ROOT / "experiments" / "results" / "spike263.json"


def run(lr):
    lr = float(lr)
    import torch
    torch.manual_seed(26_300 + (lr > 1e-2)); torch.set_num_threads(2); OUT_RAW.mkdir(parents=True, exist_ok=True)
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
    opt = torch.optim.Adam(prm.values(), lr=lr)
    for s in range(STEPS):
        z = forward(); loss = (torch.nn.functional.binary_cross_entropy_with_logits(z, Y, reduction="none") * C).sum() / C.sum()
        opt.zero_grad(); loss.backward(); opt.step()
        if s % 300 == 0:
            print(s, float(loss), flush=True)
    with torch.no_grad():
        zz = forward().numpy(); out = zz >= 0; Cn = C.numpy(); ratio = float(np.median((np.abs(zz) * (1 - Cn)).sum(1) / (1 - Cn).sum(1) / ((np.abs(zz) * Cn).sum(1) / Cn.sum(1)))); fit = ((out == Y.numpy().astype(bool)) | (C.numpy() == 0)).all(1)
    print("fit", float(fit.mean()), flush=True)
    (OUT_RAW / f"tf_lr{lr}.json").write_text(json.dumps({"nets": S139.bits(out).tolist(), "fit": fit.tolist(), "held_seen_ratio": ratio}))




def analyse():
    S210.FEATS.update(S230.feats()); res = {}
    for arm, path in (("0.003", S228.RAW / "tf_nets.json"), ("0.0003", OUT_RAW / "tf_lr0.0003.json"), ("0.03", OUT_RAW / "tf_lr0.03.json")):
        R, fr = S247.rows_for(path); d = json.loads(path.read_text())
        res[arm] = {"fit": fr, "beta_TV": float(loglin.fit(S210.groups(R, "L_TV", "nets"), 1)[0][0]) if fr >= 0.5 else None,
                    "held_seen_ratio": d.get("held_seen_ratio"), "agree": S247.agreement(R)}
    ok = [a for a in ("0.0003", "0.03") if res[a]["beta_TV"] is not None]; r6 = lambda x: round(x, 6)
    if len(ok) < 2:
        v = "NO VERDICT"; spread = None
    else:
        spread = abs(res["0.0003"]["beta_TV"] - res["0.03"]["beta_TV"]) / res["0.003"]["beta_TV"]
        v = "HELD" if r6(spread) >= 0.20 else "BROKEN" if spread < 0.05 else "NEITHER"
    res.update({"spread": spread, "verdicts": {"H263.1": v}}); OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    run(sys.argv[2]) if sys.argv[1] == "run" else analyse()
