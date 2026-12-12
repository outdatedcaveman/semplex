"""Spike 256: transformer without layer norm. See SPIKE_256_REPORT.md."""
import json, pathlib, sys
import numpy as np
from experiments import spike139 as S139
from experiments import spike210 as S210
from experiments import spike228 as S228
from experiments import spike230 as S230
from experiments import spike247 as S247
from experiments.spike228 import NT, SEEDS, D, FF, STEPS, n, K

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT_RAW = ROOT / "experiments" / "results" / "spike256_raw"
OUT = ROOT / "experiments" / "results" / "spike256.json"


def run():
    import torch
    torch.manual_seed(25_600); torch.set_num_threads(2); OUT_RAW.mkdir(parents=True, exist_ok=True)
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
    ln = lambda x: x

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
    opt = torch.optim.Adam(prm.values(), lr=1e-3)
    for s in range(3000):
        z = forward(); loss = (torch.nn.functional.binary_cross_entropy_with_logits(z, Y, reduction="none") * C).sum() / C.sum()
        opt.zero_grad(); loss.backward(); opt.step()
        if s % 300 == 0:
            print(s, float(loss), flush=True)
    with torch.no_grad():
        out = (forward() >= 0).numpy(); fit = ((out == Y.numpy().astype(bool)) | (C.numpy() == 0)).all(1)
    print("fit", float(fit.mean()), flush=True)
    (OUT_RAW / "noln.json").write_text(json.dumps({"nets": S139.bits(out).tolist(), "fit": fit.tolist()}))




def analyse():
    S210.FEATS.update(S230.feats()); res = {}
    for arm, path in (("LN", S228.RAW / "tf_nets.json"), ("NOLN", OUT_RAW / "noln.json")):
        R, fr = S247.rows_for(path); lp, lt = S210.heldout(R, "L_PN")[0], S210.heldout(R, "L_TV")[0]
        res[arm] = {"fit": fr, "ll_PN": lp, "ll_TV": lt, "ll_MS": S210.heldout(R, "L_MS")[0], "delta": lp - lt}
    ok = res["NOLN"]["fit"] >= 0.5; d1 = res["NOLN"]["delta"] - res["LN"]["delta"]; d2 = res["NOLN"]["ll_PN"] - res["LN"]["ll_PN"]
    r6 = lambda x: round(x, 6); nv = lambda s: "NO VERDICT" if not ok else s
    res.update({"d_delta": d1, "d_llPN": d2, "verdicts": {"H256.1": nv("HELD" if r6(d1) >= 0.30 else "BROKEN" if d1 <= 0 else "NEITHER"),
                                                         "H256.2": nv("HELD" if r6(d2) >= 0.20 else "BROKEN" if d2 <= 0 else "NEITHER")}})
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
