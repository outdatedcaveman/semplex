"""Spike 270: AGOP concept energy as a leading indicator of alignment (follows Spikes 265, 264). See SPIKE_270_REPORT.md."""
import json, pathlib, sys
import numpy as np
from experiments import spike214 as S214
from experiments import spike265 as S265

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike270_raw"
OUT = ROOT / "experiments" / "results" / "spike270.json"
n, K, M, D, FF = 4, 16, 32, 32, 64
XB = ((np.arange(K)[:, None] >> np.arange(n)) & 1)          # bits of each cell
FRAC = (0.05, 0.1, 0.25, 0.5, 1.0)


def concept(f):
    """Truth concept matrix G_f = E_x[Df Dfᵀ], with D_i f(x) = f(x, bit i=1) − f(x, bit i=0)."""
    y = np.array([(f >> x) & 1 for x in range(K)], float); Dm = np.zeros((K, n))
    for x in range(K):
        for i in range(n):
            Dm[x, i] = y[x | (1 << i)] - y[x & ~(1 << i)]
    return Dm.T @ Dm / K


def ce(G, A):
    na, ng = np.linalg.norm(A), np.linalg.norm(G); return 0.0 if na == 0 or ng == 0 else float((A * G).sum() / (na * ng))


def ce_adv(t, A):
    """Concept energy of the truth minus the mean over the other 15 completions of the seen cells."""
    cs = [ce(concept(g), A) for g in t["comps"]]; ti = t["comps"].index(t["f"]); return cs[ti] - (sum(cs) - cs[ti]) / 15


def labels(TL, S):
    Y = np.array([[(t["f"] >> x) & 1 for x in range(K)] for _, t in TL for _ in range(S)], float)
    C = np.array([[(t["c"] >> x) & 1 for x in range(K)] for _, t in TL for _ in range(S)], float); return Y, C


def record(out, Y, C):
    fit = ((out == Y.astype(bool)) | (C == 0)).all(1); held = ((out == Y.astype(bool)) & (C == 0)).sum(1) / (C == 0).sum(1)
    return fit.tolist(), held.tolist()


def run_mlp():  # Spike 265's MLP recipe (width 32, tanh, centred, GD 0.3, 4,000 steps), new seed, with AGOP checkpoints
    TL = S265.tasklist(); S = 10; Y, C = labels(TL, S); B = len(Y); rng = np.random.default_rng(27_001); steps = 4000
    p = {"W1": rng.normal(0, 0.5, (B, M, n)), "b1": rng.normal(0, 0.5, (B, M)), "W2": rng.normal(0, 0.5, (B, M)), "b2": np.zeros(B)}
    p0 = {k: v.copy() for k, v in p.items()}; _, _, g0 = S214.fwd(p); ck = {int(f * steps): f for f in FRAC}; rec = {}
    def agop():
        def grad(q):
            pre = np.einsum("bhn,xn->bxh", q["W1"], S214.XS) + q["b1"][:, None, :]; d = 1 - np.tanh(pre) ** 2
            return np.einsum("bxh,bh,bhn->bxn", d, q["W2"], q["W1"])
        G = grad(p) - grad(p0); return np.einsum("bxi,bxj->bij", G, G) / K
    for s in range(1, steps + 1):
        h, d, g = S214.fwd(p); dz = (S214.sig(g - g0) - Y) * C / C.sum(1, keepdims=True)
        gr = {"W2": np.einsum("bx,bxh->bh", dz, h), "b2": dz.sum(1)}; dh = dz[:, :, None] * p["W2"][:, None, :] * d
        gr["W1"] = np.einsum("bxh,xn->bhn", dh, S214.XS); gr["b1"] = dh.sum(1)
        for k in p:
            p[k] = p[k] - 0.3 * gr[k]
        if s in ck:
            _, _, g = S214.fwd(p); fit, held = record((g - g0) >= 0, Y, C); rec[str(ck[s])] = {"agop": agop().tolist(), "fit": fit, "held": held}
    RAW.mkdir(parents=True, exist_ok=True); (RAW / "mlp.json").write_text(json.dumps({"seeds": S, "ck": rec})); print("mlp done", flush=True)


def run_tf():  # Spike 265's transformer recipe, new seed; inputs relaxed to x in [0,1] for the input gradient
    import torch
    torch.manual_seed(27_002); torch.set_num_threads(2); TL = S265.tasklist(); S = 5; Yn, Cn = labels(TL, S); B = len(Yn); steps = 1500
    Y, C = torch.tensor(Yn, dtype=torch.float32), torch.tensor(Cn, dtype=torch.float32)
    P = lambda *s: torch.nn.Parameter(torch.randn(*s) * (1 / np.sqrt(s[-2] if len(s) > 2 else D)))
    prm = {"emb": torch.nn.Parameter(torch.randn(B, 2, D) * 0.5), "pos": torch.nn.Parameter(torch.randn(B, n, D) * 0.5), "out": torch.nn.Parameter(torch.randn(B, D) / np.sqrt(D))}
    for l in range(2):
        for nm in ("q", "k", "v", "o"):
            prm[f"{nm}{l}"] = P(B, D, D)
        prm[f"f1{l}"] = P(B, D, FF); prm[f"f2{l}"] = P(B, FF, D)
    ln = lambda x: (x - x.mean(-1, keepdim=True)) / (x.std(-1, keepdim=True) + 1e-5)
    def forward(X):  # X: (B, K, n) in [0,1]; at bits this equals Spike 265's embedding lookup
        x = (1 - X)[..., None] * prm["emb"][:, None, None, 0] + X[..., None] * prm["emb"][:, None, None, 1] + prm["pos"][:, None]
        for l in range(2):
            h = ln(x)
            q = torch.einsum("bxtd,bde->bxte", h, prm[f"q{l}"]); k = torch.einsum("bxtd,bde->bxte", h, prm[f"k{l}"]); v = torch.einsum("bxtd,bde->bxte", h, prm[f"v{l}"])
            a = torch.softmax(torch.einsum("bxte,bxse->bxts", q, k) / np.sqrt(D), -1)
            x = x + torch.einsum("bxte,bed->bxtd", torch.einsum("bxts,bxse->bxte", a, v), prm[f"o{l}"])
            x = x + torch.einsum("bxtf,bfd->bxtd", torch.tanh(torch.einsum("bxtd,bdf->bxtf", ln(x), prm[f"f1{l}"])), prm[f"f2{l}"])
        return torch.einsum("bxd,bd->bx", ln(x).mean(2), prm["out"])
    Xb = torch.tensor(XB, dtype=torch.float32)[None].expand(B, K, n).contiguous()
    opt = torch.optim.Adam(prm.values(), lr=3e-3); ck = {int(f * steps): f for f in FRAC}; rec = {}
    for s in range(1, steps + 1):
        loss = (torch.nn.functional.binary_cross_entropy_with_logits(forward(Xb), Y, reduction="none") * C).sum() / C.sum()
        opt.zero_grad(); loss.backward(); opt.step()
        if s in ck:
            X = Xb.clone().requires_grad_(True); z = forward(X); Gx, = torch.autograd.grad(z.sum(), X)
            G = Gx.detach().numpy() * 2  # per unit of the ±1 scale used for the MLP
            fit, held = record(z.detach().numpy() >= 0, Yn, Cn)
            rec[str(ck[s])] = {"agop": (np.einsum("bxi,bxj->bij", G, G) / K).tolist(), "fit": fit, "held": held}
    RAW.mkdir(parents=True, exist_ok=True); (RAW / "tf.json").write_text(json.dumps({"seeds": S, "ck": rec})); print("tf done", flush=True)


def per_task(arch, TL):
    R = json.loads((RAW / f"{arch}.json").read_text()); S = R["seeds"]; fin = R["ck"]["1.0"]; e = R["ck"]["0.1"]; T = len(TL)
    fit = np.array(fin["fit"]).reshape(T, S); acc = np.where(fit, np.array(fin["held"]).reshape(T, S), np.nan)
    A = np.array(e["agop"]).reshape(T, S, n, n); adv = np.array([[ce_adv(t, A[i, j]) for j in range(S)] for i, (_, t) in enumerate(TL)])
    early_held = np.array(e["held"]).reshape(T, S)
    traj = {f: float(np.mean([[ce_adv(t, np.array(R["ck"][str(f)]["agop"]).reshape(T, S, n, n)[i, j]) for j in range(S)] for i, (_, t) in enumerate(TL)])) for f in FRAC}
    return {"acc": np.nanmean(acc, 1), "adv": adv.mean(1), "early_held": early_held.mean(1), "fit": float(fit.mean()), "traj": traj}


def analyse():
    from scipy.stats import spearmanr
    TL = S265.tasklist(); fam = np.array([f for f, _ in TL]); r = {a: per_task(a, TL) for a in ("mlp", "tf")}
    ok = min(r["mlp"]["fit"], r["tf"]["fit"]) >= 0.8; nv = lambda s: "NO VERDICT" if not ok else s; r6 = lambda v: round(v, 6)
    rho = lambda a, b: float(spearmanr(a[~(np.isnan(a) | np.isnan(b))], b[~(np.isnan(a) | np.isnan(b))]).correlation)
    rho1 = {a: rho(r[a]["adv"], r[a]["acc"]) for a in r}; rho_held = {a: rho(r[a]["early_held"], r[a]["acc"]) for a in r}
    rho2 = rho(r["tf"]["adv"] - r["mlp"]["adv"], r["tf"]["acc"] - r["mlp"]["acc"])
    lead = {a: rho1[a] - rho_held[a] for a in r}
    res = {"fit": {a: r[a]["fit"] for a in r}, "rho_ce_adv_vs_final_acc": rho1, "rho_early_held_vs_final_acc": rho_held, "rho_delta": rho2,
           "ce_adv_trajectory": {a: r[a]["traj"] for a in r},
           "family_mean_ce_adv": {a: {f: float(r[a]["adv"][fam == f].mean()) for f in ("LOCAL", "CIRCUIT")} for a in r},
           "verdicts": {"H270.1": nv("HELD" if all(r6(v) >= 0.30 for v in rho1.values()) else "BROKEN" if any(v <= 0 for v in rho1.values()) else "NEITHER"),
                        "H270.2": nv("HELD" if r6(rho2) >= 0.30 else "BROKEN" if rho2 <= 0 else "NEITHER"),
                        "H270.3": nv("HELD" if all(v > 0 for v in lead.values()) else "BROKEN" if all(v < 0 for v in lead.values()) else "NEITHER")}}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"mlp": run_mlp, "tf": run_tf, "analyse": analyse}[sys.argv[1]]()
