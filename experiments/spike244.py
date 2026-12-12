"""Spike 244: tangent-kernel and Hamming-kernel costs for transformers; seed-noise ceiling. See SPIKE_244_REPORT.md."""
import json, math, pathlib, sys
import numpy as np
from experiments import spike210 as S210
from experiments import spike228 as S228
from experiments import spike230 as S230

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "experiments" / "results" / "spike244_raw"
OUT = ROOT / "experiments" / "results" / "spike244.json"
n, K, D, FF, W, NI = 4, 16, 32, 64, 32, 50
BITS = np.array([[(x >> i) & 1 for i in range(n)] for x in range(K)])
HAM = np.array([[bin(a ^ b).count("1") for b in range(K)] for a in range(K)])


def ntk(arch):
    import torch
    torch.manual_seed(24_400); bits = torch.tensor(BITS); XS = (2 * bits - 1).float(); acc = np.zeros((K, K))
    ln = lambda x: (x - x.mean(-1, keepdim=True)) / (x.std(-1, keepdim=True) + 1e-5)
    for _ in range(NI):
        if arch == "tf":
            P = lambda *s: (torch.randn(*s) / math.sqrt(s[0])).requires_grad_()
            prm = {"emb": (torch.randn(2, D) * 0.5).requires_grad_(), "pos": (torch.randn(n, D) * 0.5).requires_grad_(), "out": (torch.randn(D) / math.sqrt(D)).requires_grad_()}
            for l in range(2):
                for nm in ("q", "k", "v", "o"):
                    prm[f"{nm}{l}"] = P(D, D)
                prm[f"f1{l}"] = P(D, FF); prm[f"f2{l}"] = P(FF, D)
            def f():
                x = prm["emb"][bits] + prm["pos"][None]
                for l in range(2):
                    h = ln(x); q, k, v = h @ prm[f"q{l}"], h @ prm[f"k{l}"], h @ prm[f"v{l}"]
                    a = torch.softmax(q @ k.transpose(-1, -2) / math.sqrt(D), -1)
                    x = x + (a @ v) @ prm[f"o{l}"]; x = x + torch.tanh(ln(x) @ prm[f"f1{l}"]) @ prm[f"f2{l}"]
                return ln(x).mean(1) @ prm["out"]
        else:
            prm = {"W1": (torch.randn(W, n) * 0.5).requires_grad_(), "b1": (torch.randn(W) * 0.5).requires_grad_(), "W2": (torch.randn(W) * 0.5).requires_grad_(), "b2": torch.zeros(1, requires_grad=True)}
            f = lambda: torch.tanh(XS @ prm["W1"].T + prm["b1"]) @ prm["W2"] + prm["b2"]
        out = f(); J = []
        for i in range(K):
            g = torch.autograd.grad(out[i], list(prm.values()), retain_graph=True)
            J.append(torch.cat([x.reshape(-1) for x in g]).numpy())
        J = np.array(J); acc += J @ J.T
    return acc / NI


def kcost(Km):
    Kr = Km + 1e-6 * np.trace(Km) / K * np.eye(K); inv = np.linalg.inv(Kr)
    return lambda g: float((lambda y: y @ inv @ y)(2 * np.array([(g >> x) & 1 for x in range(K)]) - 1.0))


def ceiling(R):
    tot = 0.0; N = 0
    for r in R:
        c = np.array(r["nets"]); s = c.sum()
        if s < 2:
            continue
        for j in np.nonzero(c)[0]:
            loo = c.copy(); loo[j] -= 1; p = (loo[j] + 0.5) / (loo.sum() + 0.5 * len(c))
            tot += c[j] * math.log(p); N += c[j]
    return tot / N


def run():
    RAW.mkdir(parents=True, exist_ok=True)
    for a in ("tf", "mlp"):
        np.save(RAW / f"ntk_{a}.npy", ntk(a)); print(a, "done", flush=True)


def analyse():
    tf, mlp = S230.rows(); S210.FEATS.update(S230.feats())
    C = {"NTF": kcost(np.load(RAW / "ntk_tf.npy")), "NMLP": kcost(np.load(RAW / "ntk_mlp.npy"))}
    LS = (0.25, 0.5, 1, 2, 4)
    for l in LS:
        C[f"H{l}"] = kcost(np.exp(-HAM / l))
    for R in (tf, mlp):
        for r in R:
            for c in r["comps"]:
                for k, fn in C.items():
                    c[k] = fn(c["g"])
    for k in C:
        S210.FEATS["L_" + k] = (lambda k: lambda c, m: [-c.get(k, 0.0)])(k)
    res = {"ll": {}}
    for who, R in (("transformer", tf), ("mlp", mlp)):
        res["ll"][who] = {f: S210.heldout(R, f)[0] for f in ["L_0", "L_TV", "L_MS", "L_PN", "L_NTF", "L_NMLP"]}
        # adaptive Hamming: choose l on the fit fold, evaluate on the other
        A = [r for r in R if r["task"] % 2 == 0]; B = [r for r in R if r["task"] % 2 == 1]; ev = []
        from cerp import loglin
        for fr, er in ((A, B), (B, A)):
            best = max(LS, key=lambda l: -loglin.fit(S210.groups(fr, f"L_H{l}", "nets"), 1)[1])
            th = loglin.fit(S210.groups(fr, f"L_H{best}", "nets"), 1)[0]
            ev.append((-S210.nll_per_run(th, S210.groups(er, f"L_H{best}", "nets")), best))
        res["ll"][who]["L_Ham"] = float(np.mean([e[0] for e in ev])); res.setdefault("ham_l", {})[who] = [e[1] for e in ev]
        res.setdefault("ceiling", {})[who] = ceiling(R)
    t = res["ll"]["transformer"]; r6 = lambda x: round(x, 6)
    d1 = t["L_NTF"] - t["L_MS"]; d2 = t["L_Ham"] - t["L_MS"]
    best_law = max(v for k, v in t.items() if k != "L_0"); d3 = res["ceiling"]["transformer"] - best_law
    res.update({"d_NTF_MS": d1, "d_Ham_MS": d2, "ceiling_minus_best_tf": d3,
                "ceiling_minus_best_mlp": res["ceiling"]["mlp"] - max(v for k, v in res["ll"]["mlp"].items() if k != "L_0")})
    res["verdicts"] = {"H244.1": "HELD" if r6(d1) >= 0.10 else ("BROKEN" if t["L_NTF"] <= t["L_TV"] else "NEITHER"),
                       "H244.2": "HELD" if r6(d2) >= 0.10 else ("BROKEN" if t["L_Ham"] <= t["L_TV"] else "NEITHER"),
                       "H244.3": "HELD" if r6(d3) >= 0.30 else ("BROKEN" if d3 < 0.10 else "NEITHER")}
    OUT.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1]]()
