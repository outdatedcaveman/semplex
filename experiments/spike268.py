"""Spike 268: 16-bit alignment with energy-defined families (follows Spike 267). See SPIKE_268_REPORT.md."""
import json, math, pathlib, sys
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike268_raw"
OUT = ROOT / "experiments" / "results" / "spike268.json"
N, NTR, NTE, S, K = 16, 200, 1000, 3, 20
ALL = ((np.arange(1 << N)[:, None] >> np.arange(N)) & 1).astype(np.int8)
PM = (2 * ALL - 1).astype(np.float32)


def thr(rng, m):
    S_ = rng.choice(N, m, replace=False); w = rng.choice([-2, -1, 1, 2], m); b = int(rng.integers(-2, 3))
    return (PM[:, S_] @ w + b >= 0).astype(np.int8)


def gen(rng, kind):
    if kind in ("junta", "cjunta"):
        k = int(rng.integers(2, 6)); S_ = np.sort(rng.choice(N, k, replace=False)) if kind == "junta" else np.arange(k) + int(rng.integers(0, N - k + 1))
        tt = rng.integers(0, 2, 1 << k); return tt[(ALL[:, S_] << np.arange(k)).sum(1)].astype(np.int8)
    if kind == "thr":
        return thr(rng, int(rng.choice([3, 5, 8, 16])))
    if kind == "thr2":
        a, b = thr(rng, 3), thr(rng, 3); return (a & b) if rng.random() < 0.5 else (a | b)
    if kind == "count":
        L = int(rng.choice([2, 3])); p = rng.integers(0, 2, L); k = int(rng.integers(1, 4))
        W = np.stack([ALL[:, i:i + L] for i in range(N - L + 1)], 1); return ((W == p).all(2).sum(1) >= k).astype(np.int8)
    if kind == "parity":
        k = int(rng.choice([2, 3])); S_ = rng.choice(N, k, replace=False) if rng.random() < 0.5 else np.arange(k) + int(rng.integers(0, N - k + 1))
        return (ALL[:, S_].sum(1) % 2).astype(np.int8)
    if kind == "window":
        L = 3; g = rng.integers(0, 2, 8); W = sum(ALL[:, j:N - L + 1 + j] << j for j in range(L)); return g[W].any(1).astype(np.int8) if rng.random() < 0.5 else g[W].all(1).astype(np.int8)
    if kind == "tree":
        def node(d):
            if d == 0:
                return np.full(1 << N, rng.integers(0, 2), np.int8)
            v = int(rng.integers(0, N)); return np.where(ALL[:, v] == 1, node(d - 1), node(d - 1)).astype(np.int8)
        return node(3)


KINDS = ["junta", "cjunta", "thr", "thr2", "count", "parity", "window", "tree"]


def pool():
    cache = RAW / "pool.npz"
    if cache.exists():
        z = np.load(cache, allow_pickle=True); return list(z["kind"]), z["Y"]
    rng = np.random.default_rng(26_800); kinds, Y, seen = [], [], set()
    for kind in KINDS:
        got, tries = 0, 0
        while got < 40 and tries < 4000:
            tries += 1; y = gen(rng, kind); h = y.tobytes()
            if 0.2 <= y.mean() <= 0.8 and h not in seen:
                seen.add(h); kinds.append(kind); Y.append(y); got += 1
    Y = np.stack(Y); RAW.mkdir(parents=True, exist_ok=True); np.savez(cache, kind=np.array(kinds), Y=Y); return kinds, Y


def influence(Y):
    idx = np.arange(1 << N); return np.array([sum((y != y[idx ^ (1 << i)]).mean() for i in range(N)) for y in Y])


def path_norm(Y):
    """Path-norm estimate: tanh width-64 MLP fitted to the full truth table with a path-norm penalty."""
    import torch
    torch.manual_seed(26_801); torch.set_num_threads(4); X = torch.tensor(PM); out_pn, out_acc = [], []
    for c in range(0, len(Y), 40):
        Yc = torch.tensor(Y[c:c + 40], dtype=torch.float32); B, H = len(Yc), 64
        W1 = torch.nn.Parameter(torch.randn(B, N, H) / math.sqrt(N)); b1 = torch.nn.Parameter(torch.zeros(B, 1, H))
        W2 = torch.nn.Parameter(torch.randn(B, H) / math.sqrt(H)); b2 = torch.nn.Parameter(torch.zeros(B, 1))
        pn = lambda: (W2.abs() * (W1.abs().sum(1) + b1.abs()[:, 0])).sum(1)
        opt = torch.optim.Adam([W1, b1, W2, b2], lr=1e-2); g = torch.Generator().manual_seed(26_802 + c)
        for s in range(3000):
            i = torch.randint(0, 1 << N, (4096,), generator=g)
            z = torch.einsum("bih,bh->bi", torch.tanh(torch.einsum("in,bnh->bih", X[i], W1) + b1), W2) + b2
            loss = torch.nn.functional.binary_cross_entropy_with_logits(z, Yc[:, i], reduction="none").mean(1) + 1e-3 * pn()
            opt.zero_grad(); loss.sum().backward(); opt.step()
        with torch.no_grad():
            acc = torch.cat([((torch.einsum("bih,bh->bi", torch.tanh(torch.einsum("in,bnh->bih", X[j:j + 8192], W1) + b1), W2) + b2 >= 0).float() == Yc[:, j:j + 8192]).float() for j in range(0, 1 << N, 8192)], 1).mean(1)
        out_pn += pn().tolist(); out_acc += acc.tolist(); print("pn", c, flush=True)
    return np.array(out_pn), np.array(out_acc)


def tasks():
    cache = RAW / "tasks.json"
    if cache.exists():
        return json.loads(cache.read_text())
    kinds, Y = pool(); I = influence(Y); PN, acc = path_norm(Y); ok = acc >= 0.99
    a, b = np.polyfit(np.log(I[ok]), np.log(PN[ok]), 1); res = np.where(ok, np.log(PN) - (a * np.log(I) + b), np.nan)
    order = np.argsort(np.where(ok, res, 0.0)); okidx = [i for i in order if ok[i]]
    circ, loc = okidx[:K], okidx[-K:]
    dr = np.random.default_rng(26_803); T = []
    for fam, ids in (("LOCAL", loc), ("CIRCUIT", circ)):
        for i in ids:
            idx = dr.choice(1 << N, NTR + NTE, replace=False)
            T.append({"family": fam, "kind": kinds[i], "pool_id": int(i), "influence": float(I[i]), "pn": float(PN[i]), "residual": float(res[i]),
                      "train": idx[:NTR].tolist(), "test": idx[NTR:].tolist(), "ytr": Y[i][idx[:NTR]].tolist(), "yte": Y[i][idx[NTR:]].tolist()})
    meta = {"n_pool": len(Y), "n_pn_fit": int(ok.sum()), "slope": float(a), "intercept": float(b),
            "pool": [{"kind": k, "influence": float(I[i]), "pn": float(PN[i]), "pn_acc": float(acc[i])} for i, k in enumerate(kinds)]}
    (RAW / "pool_meta.json").write_text(json.dumps(meta)); (RAW / "tasks.json").write_text(json.dumps(T)); return T


def _data(T):
    Xtr = [ALL[t["train"]] for t in T for _ in range(S)]; Xte = [ALL[t["test"]] for t in T for _ in range(S)]
    return np.stack(Xtr), np.array([t["ytr"] for t in T for _ in range(S)], np.float32), np.stack(Xte), np.array([t["yte"] for t in T for _ in range(S)], np.float32)


def run_mlp():  # Spike 267's MLP recipe, new seed
    T = tasks(); rng = np.random.default_rng(26_804); B = len(T) * S; H = 64; Xtr, Ytr, Xte, Yte = _data(T)
    Xtr = (2 * Xtr - 1).astype(np.float32); Xte = (2 * Xte - 1).astype(np.float32)
    p = {"W1": rng.normal(0, 1 / math.sqrt(N), (B, N, H)).astype(np.float32), "b1": np.zeros((B, 1, H), np.float32),
         "W2": rng.normal(0, 1 / math.sqrt(H), (B, H, 1)).astype(np.float32), "b2": np.zeros((B, 1, 1), np.float32)}
    m = {k: np.zeros_like(v) for k, v in p.items()}; v2 = {k: np.zeros_like(v) for k, v in p.items()}
    for t in range(1, 2001):
        h = np.tanh(Xtr @ p["W1"] + p["b1"]); z = (h @ p["W2"] + p["b2"])[..., 0]
        dz = (1 / (1 + np.exp(-np.clip(z, -60, 60))) - Ytr)[..., None] / NTR
        g = {"W2": h.transpose(0, 2, 1) @ dz, "b2": dz.sum(1, keepdims=True)}; dh = dz @ p["W2"].transpose(0, 2, 1) * (1 - h * h)
        g["W1"] = Xtr.transpose(0, 2, 1) @ dh; g["b1"] = dh.sum(1, keepdims=True)
        for k in p:
            m[k] = 0.9 * m[k] + 0.1 * g[k]; v2[k] = 0.999 * v2[k] + 0.001 * g[k] ** 2
            p[k] -= 1e-2 * (m[k] / (1 - 0.9 ** t)) / (np.sqrt(v2[k] / (1 - 0.999 ** t)) + 1e-8)
    f = lambda X: (np.tanh(X @ p["W1"] + p["b1"]) @ p["W2"] + p["b2"])[..., 0] >= 0
    tr = (f(Xtr) == Ytr.astype(bool)).mean(1); te = (f(Xte) == Yte.astype(bool)).mean(1)
    (RAW / "mlp.json").write_text(json.dumps({"train": tr.tolist(), "test": te.tolist()})); print("mlp", float((tr >= 0.99).mean()), flush=True)


def run_tf():  # Spike 267's transformer recipe, new seed
    import torch
    torch.manual_seed(26_805); torch.set_num_threads(4); T = tasks(); B = len(T) * S; D, FF = 32, 64; Xtr, Ytr, Xte, Yte = _data(T)
    Xtr, Xte = torch.tensor(Xtr, dtype=torch.long), torch.tensor(Xte, dtype=torch.long); Ytr, Yte = torch.tensor(Ytr), torch.tensor(Yte)
    P = lambda *s: torch.nn.Parameter(torch.randn(*s) * (1 / np.sqrt(s[-2] if len(s) > 2 else D)))
    prm = {"emb": torch.nn.Parameter(torch.randn(B, 2, D) * 0.5), "pos": torch.nn.Parameter(torch.randn(B, N, D) * 0.5), "out": torch.nn.Parameter(torch.randn(B, D) / np.sqrt(D))}
    for l in range(2):
        for nm in ("q", "k", "v", "o"):
            prm[f"{nm}{l}"] = P(B, D, D)
        prm[f"f1{l}"] = P(B, D, FF); prm[f"f2{l}"] = P(B, FF, D)
    ln = lambda x: (x - x.mean(-1, keepdim=True)) / (x.std(-1, keepdim=True) + 1e-5)
    def forward(X):
        x = prm["emb"][torch.arange(B)[:, None, None], X] + prm["pos"][:, None]
        for l in range(2):
            h = ln(x); q = torch.einsum("bxtd,bde->bxte", h, prm[f"q{l}"]); k = torch.einsum("bxtd,bde->bxte", h, prm[f"k{l}"]); v = torch.einsum("bxtd,bde->bxte", h, prm[f"v{l}"])
            a = torch.softmax(torch.einsum("bxte,bxse->bxts", q, k) / np.sqrt(D), -1)
            x = x + torch.einsum("bxte,bed->bxtd", torch.einsum("bxts,bxse->bxte", a, v), prm[f"o{l}"])
            x = x + torch.einsum("bxtf,bfd->bxtd", torch.tanh(torch.einsum("bxtd,bdf->bxtf", ln(x), prm[f"f1{l}"])), prm[f"f2{l}"])
        return torch.einsum("bxd,bd->bx", ln(x).mean(2), prm["out"])
    opt = torch.optim.Adam(prm.values(), lr=3e-3)
    for s in range(1500):
        loss = torch.nn.functional.binary_cross_entropy_with_logits(forward(Xtr), Ytr)
        opt.zero_grad(); loss.backward(); opt.step()
        if s % 300 == 0:
            print("tf", s, loss.item(), flush=True)
    with torch.no_grad():
        tr = ((forward(Xtr) >= 0).float() == Ytr).float().mean(1).numpy()
        te = torch.cat([((forward(Xte[:, i:i + 250]) >= 0).float() == Yte[:, i:i + 250]).float() for i in range(0, NTE, 250)], 1).mean(1).numpy()
    (RAW / "tf.json").write_text(json.dumps({"train": tr.tolist(), "test": te.tolist()})); print("tf", float((tr >= 0.99).mean()), flush=True)


def analyse():
    from scipy.stats import spearmanr
    T = tasks(); res = {}; fam = np.repeat([t["family"] for t in T], S); acc = {}
    for arch in ("mlp", "tf"):
        R = json.loads((RAW / f"{arch}.json").read_text()); tr, te = np.array(R["train"]), np.array(R["test"]); fit = tr >= 0.99
        acc[arch] = np.where(fit, te, np.nan).reshape(len(T), S)
        res[arch] = {"fit": float(fit.mean()), **{f: float(te[(fam == f) & fit].mean()) for f in ("LOCAL", "CIRCUIT")}}
    ok = min(res["mlp"]["fit"], res["tf"]["fit"]) >= 0.8; r6 = lambda x: round(x, 6); nv = lambda s: "NO VERDICT" if not ok else s
    dL = res["tf"]["LOCAL"] - res["mlp"]["LOCAL"]; dC = res["tf"]["CIRCUIT"] - res["mlp"]["CIRCUIT"]; inter = dL - dC
    d = np.nanmean(acc["tf"], 1) - np.nanmean(acc["mlp"], 1); r = np.array([t["residual"] for t in T]); m = ~np.isnan(d)
    rho = float(spearmanr(r[m], d[m]).correlation)
    res.update({"kinds": {f: {k: sum(1 for t in T if t["family"] == f and t["kind"] == k) for k in KINDS} for f in ("LOCAL", "CIRCUIT")},
                "d_local": dL, "d_circuit": dC, "interaction": inter, "rho_residual_vs_tf_minus_mlp": rho,
                "verdicts": {"H268.1": nv("HELD" if r6(inter) >= 0.10 else "BROKEN" if inter <= 0 else "NEITHER"),
                             "H268.2": nv("HELD" if r6(dL) >= 0.03 and r6(-dC) >= 0.03 else "BROKEN" if dL < 0 or dC > 0 else "NEITHER"),
                             "H268.3": nv("HELD" if r6(rho) >= 0.30 else "BROKEN" if rho <= 0 else "NEITHER")}})
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"pool": pool, "tasks": tasks, "mlp": run_mlp, "tf": run_tf, "analyse": analyse}[sys.argv[1]]()
