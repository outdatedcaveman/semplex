"""Spike 265: prospective alignment (LOCAL vs CIRCUIT target families). See SPIKE_265_REPORT.md."""
import json, math, pathlib, sys
import numpy as np
from experiments import spike139 as S139
from experiments import spike155 as S155
from experiments import spike214 as S214
from experiments import spike230 as S230

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike265_raw"
OUT = ROOT / "experiments" / "results" / "spike265.json"
n, K, M, D, FF = 4, 16, 32, 32, 64


def rank_of(vals, i):
    return 1 + int((vals < vals[i] - 1e-9).sum())


def tasks():
    cache = RAW / "tasks.json"
    if cache.exists():
        return json.loads(cache.read_text())
    Phi, cost = S155.dictionary(500); rng = np.random.default_rng(26_500); fam = {"LOCAL": [], "CIRCUIT": []}; tried = 0
    while min(len(v) for v in fam.values()) < 50 and tried < 20000:
        tried += 1; ones = int(rng.integers(6, 11)); f = int(sum(1 << int(x) for x in rng.choice(K, ones, replace=False)))
        seen = rng.choice(K, 12, replace=False); c = int(sum(1 << int(x) for x in seen)); held = [x for x in range(K) if not (c >> x) & 1]
        comps = [(f & c) | sum(((m >> k) & 1) << held[k] for k in range(4)) for m in range(16)]; ti = comps.index(f)
        tv = np.array([S230.tvr(g, 1) for g in comps])
        if (tv == tv.min()).sum() == 1 and tv.argmin() == ti and len(fam["LOCAL"]) < 50:
            pn = np.array([S155.lp_predict(g, (1 << K) - 1, Phi, cost)[1] for g in comps], float)
            if rank_of(pn, ti) >= 2:
                fam["LOCAL"].append({"f": f, "c": c, "comps": comps, "tv": tv.tolist(), "pn": pn.tolist()})
        elif len(fam["CIRCUIT"]) < 50 and rank_of(tv, ti) >= 2:
            pn = np.array([S155.lp_predict(g, (1 << K) - 1, Phi, cost)[1] for g in comps], float)
            if (pn == pn.min()).sum() == 1 and pn.argmin() == ti:
                fam["CIRCUIT"].append({"f": f, "c": c, "comps": comps, "tv": tv.tolist(), "pn": pn.tolist()})
        if tried % 200 == 0:
            print(tried, {k: len(v) for k, v in fam.items()}, flush=True)
    RAW.mkdir(parents=True, exist_ok=True); fam["tried"] = tried; cache.write_text(json.dumps(fam)); return fam


def tasklist():
    F = tasks(); return [("LOCAL", t) for t in F["LOCAL"]] + [("CIRCUIT", t) for t in F["CIRCUIT"]]


def run_mlp():
    TL = tasklist(); S = 10
    Y = np.array([[(t["f"] >> x) & 1 for x in range(K)] for _, t in TL for _ in range(S)], float)
    C = np.array([[(t["c"] >> x) & 1 for x in range(K)] for _, t in TL for _ in range(S)], float)
    B = len(Y); rng = np.random.default_rng(26_501)
    p = {"W1": rng.normal(0, 0.5, (B, M, n)), "b1": rng.normal(0, 0.5, (B, M)), "W2": rng.normal(0, 0.5, (B, M)), "b2": np.zeros(B)}
    _, _, g0 = S214.fwd(p)
    for _ in range(4000):
        h, d, g = S214.fwd(p); dz = (S214.sig(g - g0) - Y) * C / C.sum(1, keepdims=True)
        gr = {"W2": np.einsum("bx,bxh->bh", dz, h), "b2": dz.sum(1)}; dh = dz[:, :, None] * p["W2"][:, None, :] * d
        gr["W1"] = np.einsum("bxh,xn->bhn", dh, S214.XS); gr["b1"] = dh.sum(1)
        for k in p:
            p[k] = p[k] - 0.3 * gr[k]
    _, _, g = S214.fwd(p); out = (g - g0) >= 0; fit = ((out == Y.astype(bool)) | (C == 0)).all(1)
    RAW.mkdir(parents=True, exist_ok=True); (RAW / "mlp.json").write_text(json.dumps({"nets": S139.bits(out).tolist(), "fit": fit.tolist(), "seeds": S}))
    print("mlp fit", float(fit.mean()), flush=True)


def run_tf():
    import torch
    torch.manual_seed(26_502); torch.set_num_threads(2); TL = tasklist(); S = 5; B = len(TL) * S
    bits = torch.tensor([[(x >> i) & 1 for i in range(n)] for x in range(K)])
    Y = torch.tensor([[(t["f"] >> x) & 1 for x in range(K)] for _, t in TL for _ in range(S)], dtype=torch.float32)
    C = torch.tensor([[(t["c"] >> x) & 1 for x in range(K)] for _, t in TL for _ in range(S)], dtype=torch.float32)
    P = lambda *s: torch.nn.Parameter(torch.randn(*s) * (1 / np.sqrt(s[-2] if len(s) > 2 else D)))
    prm = {"emb": torch.nn.Parameter(torch.randn(B, 2, D) * 0.5), "pos": torch.nn.Parameter(torch.randn(B, n, D) * 0.5), "out": torch.nn.Parameter(torch.randn(B, D) / np.sqrt(D))}
    for l in range(2):
        for nm in ("q", "k", "v", "o"):
            prm[f"{nm}{l}"] = P(B, D, D)
        prm[f"f1{l}"] = P(B, D, FF); prm[f"f2{l}"] = P(B, FF, D)
    ln = lambda x: (x - x.mean(-1, keepdim=True)) / (x.std(-1, keepdim=True) + 1e-5)
    def forward():
        x = prm["emb"][torch.arange(B)[:, None, None], bits[None].expand(B, K, n)] + prm["pos"][:, None]
        for l in range(2):
            h = ln(x)
            q = torch.einsum("bxtd,bde->bxte", h, prm[f"q{l}"]); k = torch.einsum("bxtd,bde->bxte", h, prm[f"k{l}"]); v = torch.einsum("bxtd,bde->bxte", h, prm[f"v{l}"])
            a = torch.softmax(torch.einsum("bxte,bxse->bxts", q, k) / np.sqrt(D), -1)
            x = x + torch.einsum("bxte,bed->bxtd", torch.einsum("bxts,bxse->bxte", a, v), prm[f"o{l}"])
            x = x + torch.einsum("bxtf,bfd->bxtd", torch.tanh(torch.einsum("bxtd,bdf->bxtf", ln(x), prm[f"f1{l}"])), prm[f"f2{l}"])
        return torch.einsum("bxd,bd->bx", ln(x).mean(2), prm["out"])
    opt = torch.optim.Adam(prm.values(), lr=3e-3)
    for s in range(1500):
        loss = (torch.nn.functional.binary_cross_entropy_with_logits(forward(), Y, reduction="none") * C).sum() / C.sum()
        opt.zero_grad(); loss.backward(); opt.step()
    with torch.no_grad():
        out = (forward() >= 0).numpy(); fit = ((out == Y.numpy().astype(bool)) | (C.numpy() == 0)).all(1)
    RAW.mkdir(parents=True, exist_ok=True); (RAW / "tf.json").write_text(json.dumps({"nets": S139.bits(out).tolist(), "fit": fit.tolist(), "seeds": S}))
    print("tf fit", float(fit.mean()), flush=True)


def acc(path):
    TL = tasklist(); D_ = json.loads(path.read_text()); S = D_["seeds"]; res = {"LOCAL": [], "CIRCUIT": []}
    for i, (fm, t) in enumerate(TL):
        held = [x for x in range(K) if not (t["c"] >> x) & 1]
        for j in range(S):
            if D_["fit"][i * S + j]:
                g = D_["nets"][i * S + j]; res[fm].append(np.mean([((g >> x) & 1) == ((t["f"] >> x) & 1) for x in held]))
    return {k: float(np.mean(v)) for k, v in res.items()}, float(np.mean(D_["fit"]))


def analyse():
    am, fm = acc(RAW / "mlp.json"); at, ft = acc(RAW / "tf.json"); F_ = tasks(); ok = min(fm, ft) >= 0.8 and min(len(F_["LOCAL"]), len(F_["CIRCUIT"])) >= 20
    dL = at["LOCAL"] - am["LOCAL"]; dC = at["CIRCUIT"] - am["CIRCUIT"]; inter = dL - dC; r6 = lambda x: round(x, 6); nv = lambda s: "NO VERDICT" if not ok else s
    res = {"tried": tasks()["tried"], "n_local": len(F_["LOCAL"]), "n_circuit": len(F_["CIRCUIT"]), "acc_mlp": am, "acc_tf": at, "fit": {"mlp": fm, "tf": ft}, "d_local": dL, "d_circuit": dC, "interaction": inter,
           "verdicts": {"H265.1": nv("HELD" if r6(inter) >= 0.15 else "BROKEN" if inter <= 0 else "NEITHER"),
                        "H265.2": nv("HELD" if r6(dL) >= 0.05 and r6(-dC) >= 0.05 else "BROKEN" if dL < 0 or dC > 0 else "NEITHER")}}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"tasks": tasks, "mlp": run_mlp, "tf": run_tf, "analyse": analyse}[sys.argv[1]]()
