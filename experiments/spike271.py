"""Spike 271: holonomy of Plato's-key Procrustes maps between MLPs and transformers (follows Spikes 108, 265). See SPIKE_271_REPORT.md."""
import json, pathlib, sys
from itertools import combinations, permutations
import numpy as np
from experiments import spike214 as S214
from experiments import spike265 as S265

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike271_raw"
OUT = ROOT / "experiments" / "results" / "spike271.json"
n, K, M, D, FF, S, KD = 4, 16, 32, 32, 64, 4, 8
XB = ((np.arange(K)[:, None] >> np.arange(n)) & 1)


def labels(TL):
    Y = np.array([[(t["f"] >> x) & 1 for x in range(K)] for _, t in TL for _ in range(S)], float)
    C = np.array([[(t["c"] >> x) & 1 for x in range(K)] for _, t in TL for _ in range(S)], float); return Y, C


def run_mlp():  # Spike 265's MLP recipe, new seed; representation = trained hidden layer h(x)
    TL = S265.tasklist(); Y, C = labels(TL); B = len(Y); rng = np.random.default_rng(27_101)
    p = {"W1": rng.normal(0, 0.5, (B, M, n)), "b1": rng.normal(0, 0.5, (B, M)), "W2": rng.normal(0, 0.5, (B, M)), "b2": np.zeros(B)}
    _, _, g0 = S214.fwd(p)
    for _ in range(4000):
        h, d, g = S214.fwd(p); dz = (S214.sig(g - g0) - Y) * C / C.sum(1, keepdims=True)
        gr = {"W2": np.einsum("bx,bxh->bh", dz, h), "b2": dz.sum(1)}; dh = dz[:, :, None] * p["W2"][:, None, :] * d
        gr["W1"] = np.einsum("bxh,xn->bhn", dh, S214.XS); gr["b1"] = dh.sum(1)
        for k in p:
            p[k] = p[k] - 0.3 * gr[k]
    h, _, g = S214.fwd(p); out = (g - g0) >= 0
    RAW.mkdir(parents=True, exist_ok=True); np.savez(RAW / "mlp.npz", rep=h, out=out)
    print("mlp done", flush=True)


def run_tf():  # Spike 265's transformer recipe, new seed; representation = pooled normalised residual stream
    import torch
    torch.manual_seed(27_102); torch.set_num_threads(2); TL = S265.tasklist(); Yn, Cn = labels(TL); B = len(Yn)
    Y, C = torch.tensor(Yn, dtype=torch.float32), torch.tensor(Cn, dtype=torch.float32); bits = torch.tensor(XB)
    P = lambda *s: torch.nn.Parameter(torch.randn(*s) * (1 / np.sqrt(s[-2] if len(s) > 2 else D)))
    prm = {"emb": torch.nn.Parameter(torch.randn(B, 2, D) * 0.5), "pos": torch.nn.Parameter(torch.randn(B, n, D) * 0.5), "out": torch.nn.Parameter(torch.randn(B, D) / np.sqrt(D))}
    for l in range(2):
        for nm in ("q", "k", "v", "o"):
            prm[f"{nm}{l}"] = P(B, D, D)
        prm[f"f1{l}"] = P(B, D, FF); prm[f"f2{l}"] = P(B, FF, D)
    ln = lambda x: (x - x.mean(-1, keepdim=True)) / (x.std(-1, keepdim=True) + 1e-5)
    def rep():
        x = prm["emb"][torch.arange(B)[:, None, None], bits[None].expand(B, K, n)] + prm["pos"][:, None]
        for l in range(2):
            h = ln(x)
            q = torch.einsum("bxtd,bde->bxte", h, prm[f"q{l}"]); k = torch.einsum("bxtd,bde->bxte", h, prm[f"k{l}"]); v = torch.einsum("bxtd,bde->bxte", h, prm[f"v{l}"])
            a = torch.softmax(torch.einsum("bxte,bxse->bxts", q, k) / np.sqrt(D), -1)
            x = x + torch.einsum("bxte,bed->bxtd", torch.einsum("bxts,bxse->bxte", a, v), prm[f"o{l}"])
            x = x + torch.einsum("bxtf,bfd->bxtd", torch.tanh(torch.einsum("bxtd,bdf->bxtf", ln(x), prm[f"f1{l}"])), prm[f"f2{l}"])
        return ln(x).mean(2)
    opt = torch.optim.Adam(prm.values(), lr=3e-3)
    for s in range(1500):
        loss = (torch.nn.functional.binary_cross_entropy_with_logits(torch.einsum("bxd,bd->bx", rep(), prm["out"]), Y, reduction="none") * C).sum() / C.sum()
        opt.zero_grad(); loss.backward(); opt.step()
    with torch.no_grad():
        r = rep(); out = torch.einsum("bxd,bd->bx", r, prm["out"]) >= 0
    RAW.mkdir(parents=True, exist_ok=True); np.savez(RAW / "tf.npz", rep=r.numpy(), out=out.numpy())
    print("tf done", flush=True)


def embed(R):
    """Top-KD principal coordinates of the 16 representations, centred and scaled to unit Frobenius norm."""
    Rc = R - R.mean(0); U, s, _ = np.linalg.svd(Rc, full_matrices=False); E = U[:, :KD] * s[:KD]; return E / np.linalg.norm(E)


def proc(Xa, Xb):
    """Orthogonal R minimising ||(Xa - mean) R - (Xb - mean)|| on the given rows."""
    A = Xa - Xa.mean(0); B_ = Xb - Xb.mean(0); U, _, Vt = np.linalg.svd(A.T @ B_); return U @ Vt


def curvature(H):
    return float(np.linalg.norm(H - np.eye(len(H))) / np.sqrt(2 * len(H)))


def analyse():
    from scipy.stats import spearmanr
    TL = S265.tasklist(); Y, C = labels(TL); fam = np.array([f for f, _ in TL]); rng = np.random.default_rng(27_103)
    m, t = np.load(RAW / "mlp.npz"), np.load(RAW / "tf.npz"); rows = []; within_all, mixed_all, rand_all, fits = [], [], [], []
    for i, (_, tk) in enumerate(TL):
        seen = [x for x in range(K) if (tk["c"] >> x) & 1]; held = [x for x in range(K) if not (tk["c"] >> x) & 1]; models = []
        for arch, Z in (("mlp", m), ("tf", t)):
            for j in range(S):
                b = i * S + j; ok = bool(((Z["out"][b] == Y[b].astype(bool)) | (C[b] == 0)).all()); fits.append((arch, ok))
                if ok:
                    models.append((arch, embed(Z["rep"][b]), Z["out"][b]))
        maps = {(a, b): proc(models[a][1][seen], models[b][1][seen]) for a in range(len(models)) for b in range(len(models)) if a != b}
        within, mixed = [], []
        for tri in combinations(range(len(models)), 3):
            a, b, c = tri; H = maps[(a, b)] @ maps[(b, c)] @ maps[(c, a)]; kind = {models[x][0] for x in tri}
            (within if len(kind) == 1 else mixed).append(curvature(H))
            Q = [np.linalg.qr(rng.standard_normal((KD, KD)))[0] for _ in range(3)]; rand_all.append(curvature(Q[0] @ Q[1] @ Q[2]))
        maj = lambda arch: np.array([np.mean([o[x] for a_, _, o in models if a_ == arch]) for x in held]) if any(a_ == arch for a_, _, _ in models) else None
        mm, mt = maj("mlp"), maj("tf")
        dis = None if mm is None or mt is None else float(np.mean(np.where((mm == 0.5) | (mt == 0.5), 0.5, (mm > 0.5) != (mt > 0.5))))
        if within and mixed:
            within_all += within; mixed_all += mixed
            rows.append({"family": fam[i], "within": float(np.mean(within)), "mixed": float(np.mean(mixed)), "excess": float(np.mean(mixed) - np.mean(within)), "disagree": dis})
    fit = {a: float(np.mean([ok for a_, ok in fits if a_ == a])) for a in ("mlp", "tf")}
    ratio = float(np.mean(mixed_all) / np.mean(within_all)); R = [r for r in rows if r["disagree"] is not None]
    rho = float(spearmanr([r["excess"] for r in R], [r["disagree"] for r in R]).correlation)
    ok = min(fit.values()) >= 0.8; nv = lambda s: "NO VERDICT" if not ok else s; r6 = lambda v: round(v, 6)
    res = {"fit": fit, "n_tasks": len(rows), "curv_within": float(np.mean(within_all)), "curv_mixed": float(np.mean(mixed_all)), "curv_random": float(np.mean(rand_all)),
           "ratio_mixed_within": ratio, "rho_excess_vs_disagreement": rho,
           "within_by_arch_note": "within pools MLP-only and TF-only triples",
           "family": {f: {k: float(np.mean([r[k] for r in R if r["family"] == f])) for k in ("within", "mixed", "excess", "disagree")} for f in ("LOCAL", "CIRCUIT")},
           "verdicts": {"H271.1": nv("HELD" if r6(ratio) >= 1.2 else "BROKEN" if ratio <= 1.0 else "NEITHER"),
                        "H271.2": nv("HELD" if r6(rho) >= 0.30 else "BROKEN" if rho <= 0 else "NEITHER")}}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"mlp": run_mlp, "tf": run_tf, "analyse": analyse}[sys.argv[1]]()
