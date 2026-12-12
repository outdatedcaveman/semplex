"""Spike 259: Ising (local) correlation structure of transformer vs MLP completions. See SPIKE_259_REPORT.md."""
import json, pathlib, sys
import numpy as np
from experiments import spike139 as S139
from experiments import spike214 as S214
from experiments import spike251 as S251

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike259_raw"
OUT = ROOT / "experiments" / "results" / "spike259.json"
n, K, M, NT, SEEDS = 4, 16, 32, 40, 30


def run():
    T = json.loads((S139.RAW / "runs.json").read_text())["tasks"][:NT]
    Y = np.array([[(f >> x) & 1 for x in range(K)] for f, _, _ in T for _ in range(SEEDS)], float)
    C = np.array([[(c >> x) & 1 for x in range(K)] for _, c, _ in T for _ in range(SEEDS)], float)
    B = len(Y); rng = np.random.default_rng(25_900)
    p = {"W1": rng.normal(0, 0.5, (B, M, n)), "b1": rng.normal(0, 0.5, (B, M)), "W2": rng.normal(0, 0.5, (B, M)), "b2": np.zeros(B)}
    _, _, g0 = S214.fwd(p)
    for t in range(4000):
        h, d, g = S214.fwd(p); dz = (S214.sig(g - g0) - Y) * C / C.sum(1, keepdims=True)
        gr = {"W2": np.einsum("bx,bxh->bh", dz, h), "b2": dz.sum(1)}; dh = dz[:, :, None] * p["W2"][:, None, :] * d
        gr["W1"] = np.einsum("bxh,xn->bhn", dh, S214.XS); gr["b1"] = dh.sum(1)
        for k in p:
            p[k] = p[k] - 0.3 * gr[k]
    _, _, g = S214.fwd(p); out = (g - g0) >= 0; fit = ((out == Y.astype(bool)) | (C == 0)).all(1)
    RAW.mkdir(parents=True, exist_ok=True); (RAW / "mlp30.json").write_text(json.dumps({"nets": S139.bits(out).tolist(), "fit": fit.tolist()}))
    print("mlp fit", float(fit.mean()), flush=True)


def corr_by_distance(path):
    T = json.loads((S139.RAW / "runs.json").read_text())["tasks"][:NT]; D = json.loads(pathlib.Path(path).read_text()); out = {1: [], 2: []}
    for i, (f, c, _) in enumerate(T):
        held = [x for x in range(K) if not (c >> x) & 1]
        G = [D["nets"][i * SEEDS + j] for j in range(SEEDS) if D["fit"][i * SEEDS + j]]
        if len(G) < 5:
            continue
        L = np.array([[(g >> x) & 1 for x in held] for g in G], float)
        for a in range(len(held)):
            for b in range(a + 1, len(held)):
                if L[:, a].std() == 0 or L[:, b].std() == 0:
                    continue
                d = bin(held[a] ^ held[b]).count("1"); out[1 if d == 1 else 2].append(abs(np.corrcoef(L[:, a], L[:, b])[0, 1]))
    return out


def analyse():
    tf = corr_by_distance(S251.OUT_RAW / "tf30.json"); ml = corr_by_distance(RAW / "mlp30.json")
    m = lambda v: float(np.mean(v)) if v else float("nan")
    res = {k: {"d1": m(v[1]), "d2plus": m(v[2]), "n1": len(v[1]), "n2": len(v[2])} for k, v in (("tf", tf), ("mlp", ml))}
    ok = min(res[a][b] for a in ("tf", "mlp") for b in ("n1", "n2")) >= 30
    Rt = res["tf"]["d2plus"] / res["tf"]["d1"]; Rm = res["mlp"]["d2plus"] / res["mlp"]["d1"]; d1 = res["tf"]["d1"] - res["tf"]["d2plus"]
    r6 = lambda x: round(x, 6); nv = lambda s: "NO VERDICT" if not ok else s
    res.update({"R_tf": Rt, "R_mlp": Rm, "verdicts": {"H259.1": nv("HELD" if r6(d1) >= 0.10 else "BROKEN" if d1 <= 0 else "NEITHER"),
                                                    "H259.2": nv("HELD" if r6(Rt) <= 0.8 * Rm else "BROKEN" if Rt >= Rm else "NEITHER")}})
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
