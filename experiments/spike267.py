"""Spike 267: alignment on 16-bit strings (LOCAL pattern detectors vs CIRCUIT thresholds). See SPIKE_267_REPORT.md."""
import json, math, pathlib, sys
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike267_raw"
OUT = ROOT / "experiments" / "results" / "spike267.json"
N, NTR, NTE, S = 16, 200, 1000, 3
ALL = ((np.arange(1 << N)[:, None] >> np.arange(N)) & 1).astype(np.int8)


def local_f(p, k):
    L = len(p); W = np.stack([ALL[:, i:i + L] for i in range(N - L + 1)], 1)
    return ((W == np.array(p)).all(2).sum(1) >= k).astype(np.int8)


def thr(rng):
    S_ = rng.choice(N, 3, replace=False); w = rng.choice([-2, -1, 1, 2], 3); b = int(rng.integers(-2, 3))
    return ((2 * ALL[:, S_] - 1) @ w + b >= 0).astype(np.int8), {"S": S_.tolist(), "w": w.tolist(), "b": b}


def tasks():
    cache = RAW / "tasks.json"
    if cache.exists():
        return json.loads(cache.read_text())
    rng = np.random.default_rng(26_700); dr = np.random.default_rng(26_701); T = []
    while sum(t["family"] == "LOCAL" for t in T) < 20:
        L = int(rng.choice([2, 3])); p = rng.integers(0, 2, L).tolist(); k = int(rng.choice([1, 2])); y = local_f(p, k)
        if 0.25 <= y.mean() <= 0.75:
            T.append({"family": "LOCAL", "spec": {"p": p, "k": k}, "y": y})
    while sum(t["family"] == "CIRCUIT" for t in T) < 20:
        y1, s1 = thr(rng)
        if rng.random() < 0.5:
            y, spec = y1, {"thr": [s1]}
        else:
            y2, s2 = thr(rng); op = "AND" if rng.random() < 0.5 else "OR"; y = (y1 & y2) if op == "AND" else (y1 | y2); spec = {"thr": [s1, s2], "op": op}
        if 0.25 <= y.mean() <= 0.75:
            T.append({"family": "CIRCUIT", "spec": spec, "y": y})
    out = []
    for t in T:
        idx = dr.choice(1 << N, NTR + NTE, replace=False)
        out.append({"family": t["family"], "spec": t["spec"], "train": idx[:NTR].tolist(), "test": idx[NTR:].tolist(),
                    "ytr": t["y"][idx[:NTR]].tolist(), "yte": t["y"][idx[NTR:]].tolist()})
    RAW.mkdir(parents=True, exist_ok=True); cache.write_text(json.dumps(out)); return out


def run_mlp():
    T = tasks(); rng = np.random.default_rng(26_702); B = len(T) * S; H = 64
    Xtr = np.stack([2 * ALL[t["train"]] - 1 for t in T for _ in range(S)]).astype(np.float32); Ytr = np.array([t["ytr"] for t in T for _ in range(S)], np.float32)
    Xte = np.stack([2 * ALL[t["test"]] - 1 for t in T for _ in range(S)]).astype(np.float32); Yte = np.array([t["yte"] for t in T for _ in range(S)], np.float32)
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
    RAW.mkdir(parents=True, exist_ok=True); (RAW / "mlp.json").write_text(json.dumps({"train": tr.tolist(), "test": te.tolist()})); print("mlp", float((tr >= 0.99).mean()), flush=True)


def run_tf():
    import torch
    torch.manual_seed(26_703); torch.set_num_threads(2); T = tasks(); B = len(T) * S; D, FF = 32, 64
    Xtr = torch.tensor(np.stack([ALL[t["train"]] for t in T for _ in range(S)]), dtype=torch.long); Ytr = torch.tensor([t["ytr"] for t in T for _ in range(S)], dtype=torch.float32)
    Xte = torch.tensor(np.stack([ALL[t["test"]] for t in T for _ in range(S)]), dtype=torch.long); Yte = torch.tensor([t["yte"] for t in T for _ in range(S)], dtype=torch.float32)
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
    RAW.mkdir(parents=True, exist_ok=True); (RAW / "tf.json").write_text(json.dumps({"train": tr.tolist(), "test": te.tolist()})); print("tf", float((tr >= 0.99).mean()), flush=True)


def analyse():
    T = tasks(); res = {}
    for arch in ("mlp", "tf"):
        R = json.loads((RAW / f"{arch}.json").read_text()); tr, te = np.array(R["train"]), np.array(R["test"]); fit = tr >= 0.99
        fam = np.repeat([t["family"] for t in T], S)
        res[arch] = {"fit": float(fit.mean()), **{f: float(te[(fam == f) & fit].mean()) for f in ("LOCAL", "CIRCUIT")},
                     **{f + "_all": float(te[fam == f].mean()) for f in ("LOCAL", "CIRCUIT")}}
    ok = min(res["mlp"]["fit"], res["tf"]["fit"]) >= 0.8; r6 = lambda x: round(x, 6); nv = lambda s: "NO VERDICT" if not ok else s
    dL = res["tf"]["LOCAL"] - res["mlp"]["LOCAL"]; dC = res["tf"]["CIRCUIT"] - res["mlp"]["CIRCUIT"]; inter = dL - dC
    res.update({"d_local": dL, "d_circuit": dC, "interaction": inter,
                "verdicts": {"H267.1": nv("HELD" if r6(inter) >= 0.10 else "BROKEN" if inter <= 0 else "NEITHER"),
                             "H267.2": nv("HELD" if r6(dL) >= 0.03 and r6(-dC) >= 0.03 else "BROKEN" if dL < 0 or dC > 0 else "NEITHER")}})
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"tasks": tasks, "mlp": run_mlp, "tf": run_tf, "analyse": analyse}[sys.argv[1]]()
